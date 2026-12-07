// Lexically validate each integer without fixed-width conversion. Coordinates
// may have very large denominators. A final newline is optional.
#include <cstddef>
extern "C" long validate(const char* p, std::size_t size) {
    const char* end = p + size;
    long rows = 0;
    while (p != end) {
        for (int col=0; col<6; ++col) {
            while (p!=end && (*p==' ' || *p=='\t')) ++p;
            if (p!=end && (*p=='-' || *p=='+')) ++p;
            const char* first = p;
            bool nonzero = false;
            while (p!=end && *p>='0' && *p<='9') { nonzero |= *p!='0'; ++p; }
            if (first==p || (col%2 && !nonzero)) return -1;
            while (p!=end && (*p==' ' || *p=='\t')) ++p;
            if (col<5 && (p==end || *p++!=',')) return -2;
        }
        if (p!=end && *p=='\r') ++p;
        if (p!=end && *p++!='\n') return -3;
        ++rows;
    }
    return rows;
}
