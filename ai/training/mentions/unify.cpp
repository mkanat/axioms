// Only identical folded Masses receive the same ID across index parts.
#include <cstdint>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <string>
#include <unordered_map>

int main(int n, char **args) {
  if (n < 3)
    throw std::runtime_error("Expected destination and position tables");
  std::string root = args[1];
  std::unordered_map<std::string, uint32_t> ids;
  ids.reserve(13600000);
  std::ofstream out(root + "/words");
  for (int i = 2; i < n; i++) {
    std::ifstream f(std::string(args[i]) + "/words");
    std::ofstream map(root + "/map" + std::to_string(i - 2), std::ios::binary);
    if (!f)
      throw std::runtime_error("Missing position index");
    std::string w;
    while (std::getline(f, w)) {
      auto [at, fresh] = ids.try_emplace(w, ids.size());
      if (fresh)
        out << w << '\n';
      map.write(reinterpret_cast<const char *>(&at->second), sizeof(uint32_t));
    }
    map.close();
    if (!f.eof() || !map || ids.empty() || ids.at("") != 0)
      throw std::runtime_error("Incomplete vocabulary");
    std::cerr << "Part " << i - 2 << ' ' << ids.size() - 1
              << " cumulative spellings\n";
  }
  out.close();
  if (!out)
    throw std::runtime_error("Incomplete word table");
}
