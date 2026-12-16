# Copyright 2025-2026 Geoffrey R. Scheller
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

"""
Abstract algebra Library
========================

.. admonition:: Boring Math Abstract Algebra Representation Library

    A library designed to construct concrete representations of
    abstract algebraic systems and additional non-algebraic properties
    on such.

    The term "algebra" will be used loosely to mean either an abstract
    system unique up to isomorphism, or a concrete representation of
    such a system.

    .. note::

        The separation of elements from the algebraic structures they
        belong to, and of substructures as subsets of an ambient
        structure, follows a long tradition in computer algebra systems,
        including Axiom/FriCAS, Magma, GAP and SageMath. This library's
        implementation is independent of these efforts.

.. admonition:: Future Directions

    TODO: Consider adding Python modules for

    - modules over rings (add to algebras)
    - group actions on sets (top level module)
    - laws for algebras (top level module)
    - Sylow tools for groups (top level module)
    - Galois tools for fields (top level module)

"""

__author__ = 'Geoffrey R. Scheller'
__copyright__ = 'Copyright (c) 2025-2026 Geoffrey R. Scheller'
__license__ = 'Apache License 2.0'
