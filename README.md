# Student Food Ordering System

**Data Structures | Python | Portfolio presented by Yoav Akirav**

An academic group project implementing the core operations of a campus food-ordering system with custom hash tables, binary search trees, and secondary indexes. This portfolio edition retains the original data-structure approach while correcting edge cases and adding reproducible tests and fictional demo data.

## Overview

Students place single-dish orders from campus restaurants. Orders are associated with students, restaurants and faculty pickup points. The system supports search, creation, cancellation, catalog maintenance, order reports and pickup-point consolidation.

The original project is collaborative. Yoav's documented implementation responsibilities were student insertion/removal and order creation/cancellation (including order ID allocation). Other components are shared team work; the portfolio corrections and tests are subsequent adaptations, not claims of individual original authorship.

## Data structures

```mermaid
flowchart TD
    DB[SystemDB] --> S[Students: HashLP]
    DB --> F[Faculties: HashLP]
    DB --> R[Restaurants: BST]
    R --> M[Menus: per-restaurant BST]
    DB --> O[Orders: BST]
    DB --> I[Secondary indexes: dictionaries of order IDs]
    I -. student / restaurant / pickup .-> O
```

| Repository | Implementation | Key |
|---|---|---|
| Students | Custom hash table, linear probing | Student ID |
| Faculties | Custom hash table, linear probing | Faculty ID |
| Restaurants | Custom binary search tree | Restaurant ID |
| Dishes | One binary search tree per restaurant | Dish ID |
| Orders | Custom binary search tree | Order ID |
| Secondary indexes | Python dictionaries of lists | Student, restaurant, pickup faculty |

Hash collisions use open addressing and tombstones. BST insertion, search, deletion and in-order traversal are implemented in Python; the trees are **not self-balancing**. In-order traversal sorts string IDs lexicographically (e.g. R10 before R2).

## Run locally

Python 3.10+; no external packages required. Verified using Python 3.13.5.

```bash
python demo.py
python -m unittest discover -s tests -v
```

No database server or external dataset is needed. The included sample generator creates independent fictional records: 6 faculties, 25 students, 10 restaurants, 40 dishes and 50 starting orders. These are not the original course inputs and their order totals differ.

### Example

```python
import food_ordering as app

app.reset_demo()
order_id, message = app.add_order(1, "D1", "10:00")
print(message)
print(app.get_order_details(order_id))
print(app.cancel_order(order_id))
```

The simulated ordering window is 09:00 inclusive to 11:00 exclusive; callers supply a local time string (the demo defaults to 10:00). This is not a live clock or scheduling service.

## Validation

14 automated tests passed, covering hash collisions and tombstone reuse, BST deletion, initial data migration, order creation and cancellation, student/faculty removal, restaurant and dish deletion guards, pickup reassignment, reports and shift cleanup. Cross-reference and secondary-index consistency are checked after system mutations. A separate local check also successfully migrated all 50 orders from the original Runner input, which is not distributed here.

## Complexity and trade-offs

Let `n` be the number of tree nodes, `h` the tree height, `C` hash capacity, `r` restaurant count, and `k` the number of orders in an affected index bucket.

| Operation | Complexity |
|---|---|
| Hash lookup / insertion / deletion | Expected O(1) at low load with well-distributed hashes; worst-case O(C) |
| BST search / insert / delete | O(h); O(log n) if balanced, O(n) in the worst case |
| BST in-order traversal | O(n) time, O(h) recursion stack plus O(n) output |
| Find a dish by ID | O(r + sum of searched menu heights) worst-case across restaurants |
| Allocate next order ID | O(1) |
| Remove an order from a secondary index | O(k) per affected list |

The fixed-capacity hash tables do not resize. Monotonically increasing order IDs can skew the unbalanced BST, and very deep trees may hit Python's recursion limit. Secondary indexes trade memory and deletion-update work for faster access to related records.

## Portfolio changes

- Used the runnable Runner version as the baseline, retaining its cascade-on-student-deletion policy; the alternative `Final` file had an empty main block and a different deletion policy.
- Fixed hash insertion when a full probe finds only occupied or deleted slots, unique order ID reuse after cancellation, and deletion consistency after pickup reassignment.
- Enforced global dish IDs and checked price/faculty references, duplicate faculty names and restaurant deletion status.
- Added a simulated ordering window, clearer order details and totals, student/faculty/menu reports, and deterministic pickup consolidation without moving an order twice in one call.
- Separated independent sample data and executable demo from the shared implementation, and added automated regression tests.
- Corrected the complexity documentation: the trees are not AVL or otherwise balanced automatically.

## Scope and limitations

In-memory academic simulation, not a production delivery platform. Sorted active faculty IDs approximate pickup adjacency; actual geography is not modeled. Pickup reassignment returns move records rather than sending SMS. Payments, authentication, persistent storage, real-time terminals, collection-code scanning and live delivery are outside the implementation. Student deletion cancels active orders; faculty deletion removes its students and cancels associated orders, including those assigned to that pickup point. These destructive policies are appropriate only for the demo.

See [technical report](technical_report.pdf) for the design summary and testing notes.

Original instructor materials, submission reports, personal identifiers, teammate names, and course data are excluded. Public sharing of the collaborative solution still requires the relevant permissions.
