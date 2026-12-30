// rustc -O read.rs -o read
// Read a trusted, immutable SPACE001 or SPACE002 snapshot. See FORMAT.md.
// read FILE.space SUBJECT FIRST SECOND   or   read FILE.space --batch FILE.tsv
use std::collections::HashSet;
use std::ffi::c_void;
use std::fs::{read_to_string, File};
use std::io;
use std::os::fd::AsRawFd;
use std::time::Instant;

#[cfg(not(all(target_os = "linux", target_endian = "little", target_pointer_width = "64")))]
compile_error!("This benchmark uses the 64-bit little-endian Linux mmap ABI.");

unsafe extern "C" {
    fn mmap(addr: *mut c_void, len: usize, prot: i32, flags: i32,
            fd: i32, offset: i64) -> *mut c_void;
    fn munmap(addr: *mut c_void, len: usize) -> i32;
}

struct Mapping(*mut c_void, usize);

impl Mapping {
    fn open(path: &str) -> io::Result<Self> {
        let file = File::open(path)?;
        let size = file.metadata()?.len() as usize;
        if !(136..=isize::MAX as usize).contains(&size) {
            return Err(io::Error::other("invalid snapshot size"));
        }
        // PROT_READ, MAP_PRIVATE, file offset 0.
        let ptr = unsafe { mmap(std::ptr::null_mut(), size, 1, 2, file.as_raw_fd(), 0) };
        if ptr as isize == -1 {
            return Err(io::Error::last_os_error());
        }
        assert!(!ptr.is_null());
        Ok(Self(ptr, size))
    }

    fn bytes(&self) -> &[u8] {
        // The mapping remains live for this borrow and the input file is immutable.
        unsafe { std::slice::from_raw_parts(self.0.cast(), self.1) }
    }
}

impl Drop for Mapping {
    fn drop(&mut self) {
        unsafe { munmap(self.0, self.1); }
    }
}

struct Snapshot<'a> {
    names: &'a [u8],
    sections: [&'a [u32]; 15],
}

fn row(offsets: &[u32], id: u32) -> std::ops::Range<usize> {
    let i = id as usize;
    offsets[i] as usize..offsets[i + 1] as usize
}

impl<'a> Snapshot<'a> {
    fn load(bytes: &'a [u8]) -> Self {
        let dfs = &bytes[..8] == b"SPACE002";
        assert!(dfs || &bytes[..8] == b"SPACE001", "unknown format");
        // All bit patterns are valid u64 and u32. The mapping is page aligned.
        let offsets = unsafe { bytes[8..136].align_to::<u64>() }.1;
        assert_eq!(offsets[0], 136);
        assert_eq!(offsets[15], bytes.len() as u64);
        let sections: [&[u32]; 15] = std::array::from_fn(|i| {
            let (start, end) = (offsets[i] as usize, offsets[i + 1] as usize);
            assert!(start <= end && end <= bytes.len() && end % 4 == 0);
            unsafe { bytes[start..end].align_to::<u32>() }.1
        });
        let s = &sections;
        assert!(s[0].len() == s[4].len() + 1 && s[2].len() >= s[4].len());
        assert!(s[3].len() == 4 * s[6].len() && !s[5].is_empty());
        assert!(s[7].len() == s[0].len() && s[8].len() == s[9].len());
        assert_eq!(s[10].len(), s[12].len() + 1);
        if dfs {
            assert!(s[13].len() == s[12].len() && s[14].is_empty());
        } else {
            assert!((s[13].is_empty() && s[14].is_empty()) || s[13].len() == s[10].len());
        }
        let names = &bytes[offsets[1] as usize..offsets[2] as usize];
        Self { names, sections }
    }

    fn entity(&self, name: &str) -> u32 {
        let key = name.strip_suffix("[1]").unwrap_or(name).as_bytes();
        let hash = key.iter().fold(2166136261u32, |h, &b| {
            (h ^ b as u32).wrapping_mul(16777619)
        });
        let slots = self.sections[2];
        let start = hash as usize % slots.len();
        for &slot in slots[start..].iter().chain(&slots[..start]) {
            if slot == 0 {
                break;
            }
            if &self.names[row(self.sections[0], slot - 1)] == key {
                return slot - 1;
            }
        }
        panic!("unknown Entity: {}", name);
    }

    fn group(&self, a: u32, b: u32) -> Option<u32> {
        let s = &self.sections;
        let range = row(s[7], a.min(b));
        let start = range.start;
        let i = s[8][range].binary_search(&a.max(b)).ok()?;
        Some(s[9][start + i])
    }

    fn reaches(&self, source: u32, goal: u32, work: &mut Search) -> bool {
        let s = &self.sections;
        if s[13].len() == s[12].len() {
            if goal <= s[13][source as usize] {
                return true;
            }
        } else if !s[13].is_empty() {
            let list = &s[14][row(s[13], source)];
            if list != [0] {
                return list.binary_search(&goal).is_ok();
            }
        }
        if s[12][source as usize] < goal {
            return false;
        }

        // Only visit groups that could still reach the target in topological order.
        work.stack.clear();
        work.seen.clear();
        work.stack.push(source);
        while let Some(u) = work.stack.pop() {
            for &v in &s[11][row(s[10], u)] {
                if v == goal {
                    return true;
                }
                if v > goal {
                    break;
                }
                if s[12][v as usize] >= goal && work.seen.insert(v) {
                    work.stack.push(v);
                }
            }
        }
        false
    }

    fn answer(&self, names: [&str; 3], work: &mut Search) -> u8 {
        let [p, a, b] = names.map(|name| self.entity(name));
        assert!(p != a && p != b && a != b, "need three distinct Entities");
        let (Some(x), Some(y)) = (self.group(p, a), self.group(p, b)) else {
            return 7;
        };
        if x == y {
            2
        } else if !self.reaches(x.min(y), x.max(y), work) {
            7
        } else if x < y {
            1
        } else {
            4
        }
    }
}

#[derive(Default)]
struct Search {
    stack: Vec<u32>,
    seen: HashSet<u32>,
}

fn main() -> io::Result<()> {
    let args: Vec<_> = std::env::args().collect();
    let batch = args.len() == 4 && args[2] == "--batch";
    assert!(batch || args.len() == 5, "expected snapshot and three labels or --batch FILE");
    let start = Instant::now();
    let mapping = Mapping::open(&args[1])?;
    let snapshot = Snapshot::load(mapping.bytes());
    let open_ns = start.elapsed().as_nanos();
    let mut work = Search::default();
    if !batch {
        println!("{}", snapshot.answer([&args[2], &args[3], &args[4]], &mut work));
        return Ok(());
    }

    let text = read_to_string(&args[3])?;
    let (questions, expected): (Vec<_>, Vec<_>) = text.lines().map(|line| {
        let mut fields = line.split('\t');
        let labels: [&str; 3] = std::array::from_fn(|_| fields.next().unwrap());
        let mask = fields.next().unwrap().parse::<u8>().unwrap();
        assert!(fields.next().is_none());
        (labels, mask)
    }).unzip();
    let start = Instant::now();
    let answers: Vec<_> = questions.iter().map(|&q| snapshot.answer(q, &mut work)).collect();
    let query_ns = start.elapsed().as_nanos();
    for (i, (&answer, &mask)) in answers.iter().zip(&expected).enumerate() {
        assert_eq!(answer, mask, "TSV row {}", i + 1);
    }
    let status = read_to_string("/proc/self/status")?;
    let hwm = status.lines().find_map(|l| l.strip_prefix("VmHWM:")).unwrap();
    let peak_kib = hwm.split_whitespace().next().unwrap();
    println!("{},{},{},{}", answers.len(), open_ns, query_ns, peak_kib);
    Ok(())
}
