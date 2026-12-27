// n is a power of two. Each row contains n-1 alternatives and one sentinel.
// The only operations on scores are comparison and copying.
const n = ROW_SIZEu;
@group(0) @binding(0) var<storage, read> scores: array<i32>;
@group(0) @binding(1) var<storage, read_write> ranks: array<i32>;

// Give each alternative one invocation. Compare each pair in both directions.
@compute @workgroup_size(128)
fn count(@builtin(global_invocation_id) gid: vec3u) {
    let a = gid.y;
    let b = gid.x;
    let i = a * n + b;
    let x = scores[i];
    var rank = 0;
    for (var c = 0u; c < n; c++) {
        rank += i32(scores[a * n + c] < x);
    }
    ranks[i] = select(rank, -1, a == b);
}

var<workgroup> keys: array<i32, n>;
var<workgroup> ids: array<u32, n>;
var<workgroup> starts: array<u32, n>;

fn exchange(lane:u32,width:u32,stride:u32) {
    let i = 2*lane - (lane & (stride-1));
    let j = i+stride;
    let a = keys[i];
    let b = keys[j];
    let p = ids[i];
    let q = ids[j];
    let swap = select(a > b, a < b, (i & width) != 0);
    keys[i] = select(a,b,swap);
    keys[j] = select(b,a,swap);
    ids[i] = select(p,q,swap);
    ids[j] = select(q,p,swap);
    workgroupBarrier();
}

@compute @workgroup_size(HALF_SIZE)
fn bitonic(@builtin(workgroup_id) wg: vec3u, @builtin(local_invocation_index) lane: u32) {
    let base = wg.x * n;
    let x = lane;
    let y = lane + n/2;
    ids[x] = x;
    ids[y] = y;
    keys[x] = scores[base+x];
    keys[y] = scores[base+y];
    workgroupBarrier();

    for (var width = 2u; width <= n; width *= 2) {
        for (var stride = width/2; stride > 0; stride >>= 1u) {
            exchange(lane,width,stride);
        }
    }
    // A new tie group starts at each change of score. Propagate the start index.
    starts[x] = select(0u,x,x > 0 && keys[x-1] < keys[x]);
    starts[y] = select(0u,y,keys[y-1] < keys[y]);
    workgroupBarrier();
    for (var d = 1u; d < n; d *= 2) {
        let a = max(starts[x], starts[x-min(d,x)]);
        let b = max(starts[y], starts[y-d]);
        workgroupBarrier();
        starts[x] = a;
        starts[y] = b;
        workgroupBarrier();
    }
    ranks[base+ids[x]] = i32(starts[x]);
    ranks[base+ids[y]] = select(i32(starts[y]), -1, y == n-1);
}

// All members of an unfinished group store its rank interval [lo, hi).
// Counts and pivots are indexed by the lower endpoint.
var<workgroup> first: array<atomic<u32>, n>;
var<workgroup> smaller: array<atomic<u32>, n>;
var<workgroup> tied: array<atomic<u32>, n>;
var<workgroup> unfinished: atomic<u32>;
var<workgroup> again: u32;
const copies = n / LANESu;

@compute @workgroup_size(LANES)
fn pivot(@builtin(workgroup_id) wg: vec3u, @builtin(local_invocation_index) lane: u32) {
    let base = wg.x * n;
    var lo: array<u32, copies>;
    var hi: array<u32, copies>;
    var piv: array<u32, copies>;
    var asked: array<u32, copies>;
    var steps: array<u32, copies>;
    for (var k = 0u; k < copies; k++) {
        let i = lane + k * LANESu;
        hi[k] = select(n-1,0u,i == wg.x);
        keys[i] = scores[base+i];
    }
    loop {
        for (var k = 0u; k < copies; k++) {
            let i = lane + k * LANESu;
            atomicStore(&first[i],n);
            atomicStore(&smaller[i],0u);
            atomicStore(&tied[i],0u);
        }
        if (lane == 0) { atomicStore(&unfinished,0u); }
        workgroupBarrier();
        for (var k = 0u; k < copies; k++) {
            if (hi[k] > lo[k]+1) {
                atomicMin(&first[lo[k]], lane + k * LANESu);
            }
        }
        workgroupBarrier();
        for (var k = 0u; k < copies; k++) {
            if (hi[k] > lo[k]+1) {
                let i = lane + k * LANESu;
                let ref_id = atomicLoad(&first[lo[k]]);
                piv[k] = ref_id;
                if (keys[i] < keys[ref_id]) { atomicAdd(&smaller[lo[k]],1u); }
                if (keys[i] == keys[ref_id]) { atomicAdd(&tied[lo[k]],1u); }
                asked[k] += u32(i != ref_id);
                steps[k]++;
            }
        }
        workgroupBarrier();
        for (var k = 0u; k < copies; k++) {
            if (hi[k] > lo[k]+1) {
                let i = lane + k * LANESu;
                let left = lo[k]+atomicLoad(&smaller[lo[k]]);
                let right = left+atomicLoad(&tied[lo[k]]);
                if (keys[i] < keys[piv[k]]) {
                    hi[k] = left;
                } else if (keys[i] > keys[piv[k]]) {
                    lo[k] = right;
                } else {
                    lo[k] = left;
                    hi[k] = left;
                }
                if (hi[k] > lo[k]+1) { atomicStore(&unfinished,1u); }
            }
        }
        workgroupBarrier();
        if (lane == 0) { again = atomicLoad(&unfinished); }
        if (workgroupUniformLoad(&again) == 0) { break; }
    }
    for (var k = 0u; k < copies; k++) {
        let i = lane + k * LANESu;
        ranks[base+i] = select(i32(lo[k]),-1,i == wg.x);
        // STATS
    }
}
