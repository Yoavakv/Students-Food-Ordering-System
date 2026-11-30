"""Student food ordering system — adapted from an academic group project.
Portfolio presented by Yoav Akirav. See README for scope and changes.
"""

class HashLP:
    """Fixed-capacity open-addressing hash table with linear probing."""
    TOMBSTONE = object()

    def __init__(self, capacity=512):
        if capacity <= 0:
            raise ValueError('capacity must be positive')
        self.capacity = capacity
        self.keys = [None] * capacity
        self.values = [None] * capacity
        self.size = 0

    def _hash(self, key):
        return hash(key) % self.capacity

    def _probe(self, start):
        for i in range(self.capacity):
            yield ((start + i) % self.capacity)

    def _find_slot(self, key, for_insert=False):
        start = self._hash(key)
        first_free = None
        for pos in self._probe(start):
            k = self.keys[pos]
            if k is None:
                return (first_free if for_insert and first_free is not None else pos, False)
            if k is HashLP.TOMBSTONE:
                if first_free is None:
                    first_free = pos
                continue
            if k == key:
                return (pos, True)
        return (first_free, False) if for_insert and first_free is not None else (-1, False)

    def set(self, key, value):
        pos, found = self._find_slot(key, True)
        if pos == -1:
            raise RuntimeError('hash full')
        if not found:
            self.size += 1
            self.keys[pos] = key
        self.values[pos] = value

    def get(self, key, default=None):
        pos, found = self._find_slot(key, False)
        return self.values[pos] if found else default

    def delete(self, key):
        pos, found = self._find_slot(key, False)
        if not found:
            return False
        self.keys[pos] = HashLP.TOMBSTONE
        self.values[pos] = None
        self.size -= 1
        return True

    def items(self):
        for k, v in zip(self.keys, self.values):
            if k not in (None, self.TOMBSTONE):
                yield (k, v)

class BSTNode:
    __slots__ = ('key', 'value', 'left', 'right')

    def __init__(self, key, value):
        self.key = key
        self.value = value
        self.left = None
        self.right = None

class BST:
    """Ordinary, unbalanced binary search tree; operations depend on height."""

    def __init__(self):
        self.root = None

    def insert(self, key, value):

        def _ins(n, k, v):
            if n is None:
                return BSTNode(k, v)
            if k < n.key:
                n.left = _ins(n.left, k, v)
            elif k > n.key:
                n.right = _ins(n.right, k, v)
            else:
                n.value = v
            return n
        self.root = _ins(self.root, key, value)

    def find(self, key):
        n = self.root
        while n:
            if key < n.key:
                n = n.left
            elif key > n.key:
                n = n.right
            else:
                return n.value
        return None

    def _min_node(self, n):
        while n.left:
            n = n.left
        return n

    def delete(self, key):

        def _del(n, k):
            if not n:
                return (None, False)
            if k < n.key:
                n.left, ok = _del(n.left, k)
                return (n, ok)
            if k > n.key:
                n.right, ok = _del(n.right, k)
                return (n, ok)
            if not n.left:
                return (n.right, True)
            if not n.right:
                return (n.left, True)
            s = self._min_node(n.right)
            n.key, n.value = (s.key, s.value)
            n.right, _ = _del(n.right, s.key)
            return (n, True)
        self.root, ok = _del(self.root, key)
        return ok

    def inorder(self):
        out = []

        def _in(n):
            if not n:
                return
            _in(n.left)
            out.append((n.key, n.value))
            _in(n.right)
        _in(self.root)
        return out

class Student:

    def __init__(self, sid, first, last, faculty_id):
        self.id = sid
        self.first = first
        self.last = last
        self.faculty_id = faculty_id

class Faculty:

    def __init__(self, fid, name):
        self.id = fid
        self.name = name

class Dish:

    def __init__(self, did, name, price, rid, desc=''):
        self.id = did
        self.name = name
        self.price = price
        self.restaurant_id = rid
        self.description = desc

class Restaurant:

    def __init__(self, rid, name, spec):
        self.id = rid
        self.name = name
        self.specialty = spec
        self.menu = BST()

class Order:

    def __init__(self, oid, sid, did, rid, price, faculty_id):
        self.id = oid
        self.student_id = sid
        self.dish_id = did
        self.restaurant_id = rid
        self.price = price
        self.faculty_id = faculty_id

class SystemDB:
    """In-memory repositories plus secondary indexes for active orders."""

    def __init__(self):
        self.students = HashLP(1024)
        self.faculties = HashLP(128)
        self.restaurants = BST()
        self.orders = BST()
        self.orders_by_student = {}
        self.orders_by_restaurant = {}
        self.orders_by_faculty = {}
        self.faculty_id_by_name = {}
        self.next_order_id = 1

    def _idx_add(self, o: Order):
        self.orders_by_student.setdefault(o.student_id, []).append(o.id)
        self.orders_by_restaurant.setdefault(o.restaurant_id, []).append(o.id)
        self.orders_by_faculty.setdefault(o.faculty_id, []).append(o.id)

    def _idx_rm(self, o: Order):

        def rm(m, k, oid):
            arr = m.get(k, [])
            m[k] = [x for x in arr if x != oid]
            if not m[k]:
                m.pop(k, None)
        rm(self.orders_by_student, o.student_id, o.id)
        rm(self.orders_by_restaurant, o.restaurant_id, o.id)
        rm(self.orders_by_faculty, o.faculty_id, o.id)
DB = SystemDB()

def migrate_from_plain_dicts(DB, faculties_d, students_d, restaurants_d, dishes_d, orders_d):
    for fid, name in faculties_d.items():
        DB.faculties.set(fid, Faculty(fid, name))
        DB.faculty_id_by_name[name] = fid
    for sid, s in students_d.items():
        fname = s['faculty']
        fid = DB.faculty_id_by_name.get(fname, fname)
        if DB.faculties.get(fid) is None:
            raise ValueError(f'Unknown faculty: {fid}')
        DB.students.set(sid, Student(sid, s['first_name'], s['last_name'], fid))
    for rid, r in restaurants_d.items():
        DB.restaurants.insert(rid, Restaurant(rid, r['name'], r['specialty']))
    for did, d in dishes_d.items():
        rid = d['restaurant_id']
        rest = DB.restaurants.find(rid)
        if not rest:
            raise ValueError(f'Unknown restaurant: {rid}')
        rest.menu.insert(did, Dish(did, d['name'], d['price'], rid, d.get('description', '')))

    def resolve_dish_id_and_price(rid, dish_name):
        rest = DB.restaurants.find(rid)
        if not rest:
            return (None, None)
        for did, obj in rest.menu.inorder():
            if obj.name == dish_name:
                return (did, obj.price)
        return (None, None)
    for oid, o in orders_d.items():
        rid, sid = (o['restaurant_id'], o['student_id'])
        did, price = resolve_dish_id_and_price(rid, o['dish'])
        st = DB.students.get(sid)
        if st and did:
            obj = Order(oid, sid, did, rid, price if price is not None else 0, st.faculty_id)
            DB.orders.insert(oid, obj)
            DB._idx_add(obj)
            DB.next_order_id = max(DB.next_order_id, oid + 1)
        else:
            raise ValueError(f'Invalid order reference: {oid}')

def reset_demo():
    """Reset the in-memory system with fresh, fictional sample records."""
    global DB
    from sample_data import build_sample_data
    DB = SystemDB()
    migrate_from_plain_dicts(DB, *build_sample_data())
    return DB

def hashing_probe(table: HashLP, key, op='find'):
    if op not in ('find', 'insert'):
        raise ValueError('op must be find or insert')
    pos, found = table._find_slot(key, for_insert=True)
    if found:
        return (1, pos)
    if pos == -1:
        return (-1, -1)
    return (2, pos)

def find_faculty(faculty_id):
    f = DB.faculties.get(faculty_id)
    return 'No faculties were found' if not f else f'id: {f.id}, name: {f.name}'

def get_order_details(order_id):
    """Return printable order details, including the current pickup point."""
    o = DB.orders.find(order_id)
    if not o:
        return 'No order was found'
    st = DB.students.get(o.student_id)
    rest = DB.restaurants.find(o.restaurant_id)
    dish = rest.menu.find(o.dish_id)
    return f'Order {o.id}: student {st.id} ({st.first} {st.last}), {rest.name} ({rest.id}), {dish.name} ({dish.id}), ILS {o.price:.2f}, pickup {o.faculty_id}'

def find_restaurant(restaurant_id):
    r = DB.restaurants.find(restaurant_id)
    return 'No restaurants were found' if not r else f'id: {r.id}, name: {r.name}, specialty: {r.specialty}'

def add_dish(dish_id, name, price, restaurant_id, description=''):
    r = DB.restaurants.find(restaurant_id)
    if not r or not isinstance(price, (int, float)) or (not 0 <= price < float('inf')):
        return False
    for _, restaurant in DB.restaurants.inorder():
        if restaurant.menu.find(dish_id):
            return False
    r.menu.insert(dish_id, Dish(dish_id, name, price, restaurant_id, description))
    return True

def remove_dish(restaurant_id, dish_id):
    r = DB.restaurants.find(restaurant_id)
    if not r:
        return False
    for oid in DB.orders_by_restaurant.get(restaurant_id, []):
        o = DB.orders.find(oid)
        if o and o.dish_id == dish_id:
            return False
    return DB.restaurants.find(restaurant_id).menu.delete(dish_id)

def add_restaurant(restaurant_id, name, specialty):
    if DB.restaurants.find(restaurant_id):
        return (False, 'Restaurant not added')
    DB.restaurants.insert(restaurant_id, Restaurant(restaurant_id, name, specialty))
    return (True, 'Restaurant added successfully')

def remove_restaurant(restaurant_id):
    if not DB.restaurants.find(restaurant_id):
        return (False, 'Restaurant not found')
    if DB.orders_by_restaurant.get(restaurant_id):
        return (False, 'Cannot remove: restaurant has active orders')
    return (DB.restaurants.delete(restaurant_id), 'Restaurant removed successfully')

def add_faculty(faculty_id, name):
    if DB.faculties.get(faculty_id) or name in DB.faculty_id_by_name:
        return False
    DB.faculties.set(faculty_id, Faculty(faculty_id, name))
    DB.faculty_id_by_name[name] = faculty_id
    return True

def remove_faculty(faculty_id):
    """Cascade to enrolled students and orders assigned to this pickup point."""
    faculty = DB.faculties.get(faculty_id)
    if not faculty:
        return False
    for sid, student in list(DB.students.items()):
        if student.faculty_id == faculty_id:
            remove_student(sid)
    for oid in list(DB.orders_by_faculty.get(faculty_id, [])):
        cancel_order(oid)
    DB.faculty_id_by_name.pop(faculty.name, None)
    return DB.faculties.delete(faculty_id)

def add_student(student_id, first_name, last_name, faculty_name_or_id):
    fid = DB.faculty_id_by_name.get(faculty_name_or_id, faculty_name_or_id)
    if DB.faculties.get(fid) is None:
        return (False, 'Faculty not found')
    if DB.students.get(student_id):
        return (False, 'Student ID already exists')
    DB.students.set(student_id, Student(student_id, first_name, last_name, fid))
    return (True, 'Student added successfully')

def remove_student(student_id):
    """Remove a student and cancel their active orders (Runner policy)."""
    if not DB.students.get(student_id):
        return (False, 'Student not found')
    orders = list(DB.orders_by_student.get(student_id, []))
    for oid in orders:
        cancel_order(oid)
    ok = DB.students.delete(student_id)
    return (ok, f'Student removed; {len(orders)} active orders cancelled.')

def _next_order_id():
    oid = DB.next_order_id
    DB.next_order_id += 1
    return oid

def add_order(student_id, dish_id, order_time='10:00'):
    """Create one order in the simulated 09:00–11:00 ordering window."""
    from datetime import time
    try:
        current = time.fromisoformat(order_time)
    except (ValueError, TypeError):
        return (None, 'Invalid order time (use HH:MM).')
    if current.tzinfo is not None or not time(9) <= current < time(11):
        return (None, 'Ordering is closed.')
    st = DB.students.get(student_id)
    if not st:
        return (None, 'Student not found.')
    dish_obj, rid = (None, None)
    for _rid, r in DB.restaurants.inorder():
        d = r.menu.find(dish_id)
        if d:
            dish_obj = d
            rid = _rid
            break
    if not dish_obj:
        return (None, 'Dish not found.')
    oid = _next_order_id()
    o = Order(oid, student_id, dish_id, rid, dish_obj.price, st.faculty_id)
    DB.orders.insert(oid, o)
    DB._idx_add(o)
    return (oid, f'Order {oid} created successfully.')

def cancel_order(order_id):
    o = DB.orders.find(order_id)
    if not o:
        return (False, 'Order not found.')
    DB._idx_rm(o)
    deleted = DB.orders.delete(order_id)
    ok = deleted is not None and deleted is not False
    return (ok, 'Order cancelled successfully.' if ok else 'Failed to cancel order.')

def merge_pickup_points(max_total=100):
    """Move low-value active pickup points to adjacent active faculty IDs.

    Sorted IDs stand in for physical adjacency. Protect one destination per
    merge so no order moves back or is moved twice in the same call.
    Returns move records for simulated customer notifications.
    """
    if max_total < 0:
        raise ValueError('max_total must be nonnegative')
    totals = faculty_order_totals()
    fids = sorted((fid for fid, total in totals.items() if DB.orders_by_faculty.get(fid)))
    protected = set()
    removed = set()
    changes = []
    for i, fid in enumerate(fids):
        if fid in protected or fid in removed or totals[fid] > max_total:
            continue
        candidates = [j for j in (i + 1, i - 1) if 0 <= j < len(fids) and fids[j] not in removed]
        if not candidates:
            continue
        target = fids[candidates[0]]
        moved = list(DB.orders_by_faculty.get(fid, []))
        for oid in moved:
            o = DB.orders.find(oid)
            DB._idx_rm(o)
            o.faculty_id = target
            DB._idx_add(o)
        changes.append((fid, target, moved))
        totals[target] += totals[fid]
        totals[fid] = 0
        removed.add(fid)
        protected.add(target)
    return changes

def close_shift_delete_all_orders():
    all_oids = [oid for oid, _ in DB.orders.inorder()]
    for oid in all_oids:
        cancel_order(oid)
    DB.orders_by_student.clear()
    DB.orders_by_restaurant.clear()
    DB.orders_by_faculty.clear()
    return True

def get_student_faculty(student_id):
    st = DB.students.get(student_id)
    if not st:
        return None
    f = DB.faculties.get(st.faculty_id)
    return None if not f else f'id: {f.id}, name:{f.name}'

def count_orders_by_faculty(faculty_id):
    oids = DB.orders_by_faculty.get(faculty_id)
    return len(oids) if oids else 0

def faculty_orders_summary():
    totals = faculty_order_totals()
    return '\n'.join((f'{DB.faculties.get(fid).name} ({fid}): {count_orders_by_faculty(fid)} orders, ILS {totals[fid]:.2f}' for fid in sorted(totals)))

def orders_by_restaurant(rid):
    r = DB.restaurants.find(rid)
    if not r:
        return f'Restaurant {rid} not found.'
    oids = sorted(DB.orders_by_restaurant.get(rid, []))
    return f'{r.name} ({rid}) — {len(oids)} orders' + ''.join(('\n- ' + get_order_details(oid) for oid in oids))

def total_orders_count():
    pairs = DB.orders.inorder()
    return f'There are {len(pairs)} active orders, total ILS {sum((o.price for _, o in pairs)):.2f}.'

def find_dish(did):
    for rid, r in DB.restaurants.inorder():
        d = r.menu.find(did)
        if d:
            return f'{r.name} ({rid}) — {d.name} ({did}), {d.price}₪'
    return f'Dish {did} not found in any restaurant.'

def find_cheapest_dish(rid):
    r = DB.restaurants.find(rid)
    if not r:
        return f'Restaurant {rid} not found.'
    dishes = [d for _, d in r.menu.inorder()]
    if not dishes:
        return f'No dishes found for restaurant {r.name} ({rid}).'

    def get_price(dish):
        return dish.price
    cheapest = min(dishes, key=get_price)
    return f'Cheapest dish in {r.name} ({rid}): {cheapest.name} ({cheapest.id}) — {cheapest.price}₪'

def find_student(student_id):
    f = DB.students.get(student_id)
    return 'No students were found' if not f else f'id: {student_id}, name: {f.first} {f.last}'

def faculty_order_totals():
    """Return order values per pickup faculty, including zero-order faculties."""
    return {fid: sum((DB.orders.find(oid).price for oid in DB.orders_by_faculty.get(fid, []))) for fid, _ in DB.faculties.items()}

def orders_by_student(student_id):
    return [get_order_details(oid) for oid in sorted(DB.orders_by_student.get(student_id, []))]

def orders_for_faculty(faculty_id):
    return [get_order_details(oid) for oid in sorted(DB.orders_by_faculty.get(faculty_id, []))]

def pickup_point(order_id):
    order = DB.orders.find(order_id)
    return order.faculty_id if order else None

def restaurant_menu(restaurant_id):
    restaurant = DB.restaurants.find(restaurant_id)
    if not restaurant:
        return []
    return [(did, dish.name, dish.price) for did, dish in restaurant.menu.inorder()]
