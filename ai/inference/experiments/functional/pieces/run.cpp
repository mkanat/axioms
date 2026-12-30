#include "pieces.hpp"
#include <charconv>
#include <iterator>

Bytes read(const std::string &file) {
  std::ifstream f(file, std::ios::binary);
  if (!f)
    throw std::runtime_error("cannot read " + file);
  return Bytes(std::istreambuf_iterator<char>(f), {});
}
std::vector<U> ranks(const std::string &file) {
  auto bytes = read(file);
  size_t n = get(bytes, 4, 4), len = n * (n - 1) / 2;
  if (bytes.size() < 10 || n < 2 || get(bytes, 0, 4) != 0x31305253 ||
      bytes[9] != 4 || bytes.size() != 10 + (len + 1) / 2)
    throw std::runtime_error("expected SR01");
  std::vector<U> x(len);
  for (size_t i = 0; i < len; ++i)
    x[i] = (bytes[10 + i / 2] >> (4 * (i % 2))) & 15;
  return x;
}
void test(const std::string &name, Values x, const std::string &file = "") {
  auto bytes = compile(x);
  if (!file.empty()) {
    {
      std::ofstream f(file, std::ios::binary);
      f.write((const char *)bytes.data(), bytes.size());
      if (!f)
        throw std::runtime_error("write failed");
    }
    bytes = read(file);
  }
  for (size_t i = 0; i < x.size(); ++i)
    if (at(bytes, i) != x[i])
      throw std::runtime_error("mismatch at " + std::to_string(i));
  if (!name.empty())
    std::cout << name << "," << x.size() << "," << unsigned(bytes[5]) << ","
              << header + byte_count(x.size(), bytes[5]) << "," << bytes.size()
              << "," << unsigned(bytes[4]) << "\n";
}
U parse(const std::string &s) {
  U x;
  auto [last, err] = std::from_chars(s.data(), s.data() + s.size(), x);
  if (err != std::errc{} || last != s.data() + s.size())
    throw std::runtime_error("expected unsigned integer");
  return x;
}
int main(int argc, char **argv) {
  std::string command = argc > 1 ? argv[1] : "";
  if (command == "get" && argc == 4) {
    std::cout << at(read(argv[2]), parse(argv[3])) << "\n";
    return 0;
  }
  if (command == "text" && argc == 3) {
    std::vector<U> x;
    for (std::string s; std::cin >> s;)
      x.push_back(parse(s));
    if (x.empty())
      throw std::runtime_error("empty input");
    test("text", x, argv[2]);
    return 0;
  }
  if (command != "study" || argc != 5) {
    std::cerr
        << "text OUT < LIST | get FILE INDEX | study GRAPH SEMANTIC OUTDIR\n";
    return 2;
  }
  std::mt19937_64 rng(6077);
  for (unsigned w = 1; w <= 64; ++w)
    for (size_t n : {1, 2, 15, 16, 17, 35, 1023, 4095, 4096, 4097, 8200}) {
      std::vector<U> x(n);
      for (auto &v : x)
        v = rng() >> (64 - w);
      test("", x);
      for (size_t i = 0; i < n; ++i)
        x[i] = i % 17 < 2 ? x[i] : U(500000) - i * 73;
      test("", x);
    }
  std::cout << "list,entries,width,packed_bytes,chosen_bytes,mode\n";
  std::vector<U> x(1 << 20);
  for (size_t i = 0; i < x.size(); ++i)
    x[i] = i * i + 2;
  test("quadratic", x);
  for (size_t i = 0; i < x.size(); ++i)
    x[i] = (i % 13) * 23;
  test("periodic", x);
  for (size_t i = 0; i < x.size(); ++i) {
    U j = i % 4096;
    switch (i / 1024 % 4) {
    case 0:
      x[i] = j * j + 7;
      break;
    case 1:
      x[i] = i % 11;
      break;
    case 2:
      x[i] = 9000 + rng() % 32;
      break;
    default:
      x[i] = j % 101 == 0 ? 74 : 5 * j;
      break;
    }
  }
  test("mixed", x);
  std::shuffle(x.begin(), x.end(), rng);
  test("shuffled-mixed", x);
  for (auto &v : x)
    v = rng() % 16;
  test("uniform", x);
  for (int arg : {2, 3}) {
    auto y = ranks(argv[arg]);
    std::string name = arg == 2 ? "graph" : "semantic";
    test(name, y, std::string(argv[4]) + "/" + name + ".fc");
    std::shuffle(y.begin(), y.end(), rng);
    test(name + "-shuffled", y);
  }
}
