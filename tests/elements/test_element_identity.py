# Copyright 2026 Geoffrey R. Scheller
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

"""Element uniqueness (interning) and hashability across all algebras."""

from boring_math.abstract_algebra.algebras import (
    AbelianGroup,
    BaseSet,
    CommutativeMonoid,
    CommutativeSemigroup,
    Field,
    Group,
    Monoid,
    Ring,
    Semigroup,
)

# The integers mod 5 as reps


def narrow5(m: int) -> int:
    return m % 5


def add5(m: int, n: int) -> int:
    return (m + n) % 5


def mult5(m: int, n: int) -> int:
    return (m * n) % 5


def neg5(m: int) -> int:
    return (-m) % 5


def inv5(m: int) -> int:
    if m % 5 == 0:
        raise ValueError('0 is not invertible')
    return pow(m, -1, 5)


def all_algebras() -> list[BaseSet[int]]:
    return [
        Semigroup(mult5, narrow5),
        Monoid(mult5, 1, narrow5),
        Group(add5, 0, neg5, narrow5),  # Z/5 written multiplicatively
        CommutativeSemigroup(add5, narrow5),
        CommutativeMonoid(add5, 0, narrow5),
        AbelianGroup(add5, 0, neg5, narrow5),
        Ring(add5, mult5, 1, 0, neg5, narrow5),
        Field(mult5, add5, 1, 0, neg5, inv5, narrow5),
    ]


class TestHashable:
    def test_elements_hashable(self) -> None:
        for algebra in all_algebras():
            for n in range(5):
                assert hash(algebra(n)) == hash(n)

    def test_hash_consistent_with_eq(self) -> None:
        for algebra in all_algebras():
            for m in range(10):
                for n in range(10):
                    a, b = algebra(m), algebra(n)
                    if a == b:
                        assert hash(a) == hash(b)

    def test_elements_in_sets(self) -> None:
        for algebra in all_algebras():
            elements = {algebra(n) for n in range(20)}
            assert len(elements) == 5
            assert algebra(7) in elements

    def test_elements_as_dict_keys(self) -> None:
        for algebra in all_algebras():
            d = {algebra(n): n for n in range(5)}
            assert d[algebra(12)] == 2

    def test_equal_elements_of_different_algebras(self) -> None:
        # __eq__ ignores which concrete algebra an element belongs to,
        # so equal elements of different algebras must hash equally.
        g1 = Group(add5, 0, neg5, narrow5)
        g2 = Group(add5, 0, neg5, narrow5)
        assert g1(3) == g2(3)
        assert hash(g1(3)) == hash(g2(3))
        assert len({g1(3), g2(3)}) == 1


class TestInterning:
    def test_reps_give_unique_elements(self) -> None:
        for algebra in all_algebras():
            for n in range(5):
                assert algebra(n) is algebra(n + 5)

    def test_group_negative_powers_interned(self) -> None:
        g = Group(add5, 0, neg5, narrow5)
        for n in range(5):
            for k in range(1, 7):
                assert g(n) ** -k is g((-k * n) % 5)

    def test_group_inverse(self) -> None:
        g = Group(add5, 0, neg5, narrow5)
        one = g(0)
        for n in range(5):
            x = g(n)
            assert x * x**-1 is one
            assert x**-1 * x is one

    def test_abelian_group_negation_interned(self) -> None:
        a = AbelianGroup(add5, 0, neg5, narrow5)
        for n in range(5):
            assert -a(n) is a((-n) % 5)
            assert a(n) * -2 is a((-2 * n) % 5)

    def test_field_negative_powers_interned(self) -> None:
        f = Field(mult5, add5, 1, 0, neg5, inv5, narrow5)
        for n in range(1, 5):
            for k in range(1, 7):
                assert f(n) ** -k is f(pow(n, -k, 5))
            assert f(n) / f(n) is f(1)
