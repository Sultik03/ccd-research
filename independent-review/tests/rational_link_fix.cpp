// Supplies the one template instantiation missing from rational-cpp 1e91438 that
// Tight Inclusion 6f84001a's rational build needs (Claude review workaround; library untouched).
// Body identical to rational-cpp's own template (rational.cpp: operator>(T) for T=Rational).
#include <rational/rational.hpp>
namespace rational {
template <> bool Rational::operator><Rational>(Rational r1) { return mpq_cmp(value, r1.value) > 0; }
}
