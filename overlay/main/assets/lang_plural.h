#pragma once

#include <cstddef>
#include <cstdint>
#include <cstdio>
#include <cstring>

const char* LangCurrent();
uint32_t LangRevision();

inline void LangFormatBookCount(uint32_t count, char* out, size_t size) {
    if (out == nullptr || size == 0) {
        return;
    }
    const char* language = LangCurrent();
    if (language != nullptr && std::strcmp(language, "pl-PL") == 0) {
        const uint32_t last = count % 10;
        const uint32_t last_two = count % 100;
        const char* noun = count == 1 ? "książka" :
            (last >= 2 && last <= 4 && (last_two < 12 || last_two > 14) ? "książki" : "książek");
        std::snprintf(out, size, "%u %s", static_cast<unsigned>(count), noun);
        return;
    }
    std::snprintf(out, size, "%u %s", static_cast<unsigned>(count), count == 1 ? "book" : "books");
}
