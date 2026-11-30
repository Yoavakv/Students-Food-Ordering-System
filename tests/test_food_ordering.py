import unittest
import food_ordering as app


class DataStructureTests(unittest.TestCase):
    def test_hash_collision_and_deletion(self):
        table = app.HashLP(3)
        table.set(0, 'a')
        table.set(3, 'b')
        table.set(6, 'c')
        self.assertTrue(table.delete(0))
        self.assertEqual(table.get(3), 'b')
        self.assertEqual(app.hashing_probe(table, 9, 'insert')[0], 2)
        table.set(9, 'd')
        self.assertEqual(table.size, 3)
        self.assertEqual(table.get(9), 'd')
        self.assertEqual(app.hashing_probe(table, 12, 'insert'), (-1, -1))
        with self.assertRaises(RuntimeError):
            table.set(12, 'e')

    def test_hash_update_and_missing(self):
        table = app.HashLP(4)
        table.set(1, 'a')
        table.set(1, 'b')
        self.assertEqual(table.size, 1)
        self.assertEqual(table.get(1), 'b')
        self.assertFalse(table.delete(8))
        self.assertIsNone(table.get(8))

    def test_bst_delete_cases(self):
        tree = app.BST()
        for key in (5, 3, 8, 2, 4, 7, 9, 6):
            tree.insert(key, str(key))
        for key in (2, 7, 5):  # leaf, one child, two children
            self.assertTrue(tree.delete(key))
            self.assertIsNone(tree.find(key))
        self.assertEqual([k for k, _ in tree.inorder()], [3, 4, 6, 8, 9])
        self.assertFalse(tree.delete(100))


class SystemTests(unittest.TestCase):
    def setUp(self):
        app.reset_demo()

    def assert_consistent(self):
        db = app.DB
        expected = [{}, {}, {}]
        for oid, order in db.orders.inorder():
            student = db.students.get(order.student_id)
            rest = db.restaurants.find(order.restaurant_id)
            self.assertIsNotNone(student)
            self.assertIsNotNone(db.faculties.get(student.faculty_id))
            self.assertIsNotNone(db.faculties.get(order.faculty_id))
            self.assertIsNotNone(rest)
            self.assertIsNotNone(rest.menu.find(order.dish_id))
            for mapping, key in zip(expected, (order.student_id, order.restaurant_id, order.faculty_id)):
                mapping.setdefault(key, []).append(oid)
        for actual, target in zip((db.orders_by_student, db.orders_by_restaurant, db.orders_by_faculty), expected):
            self.assertEqual({k: sorted(v) for k, v in actual.items()}, target)

    def test_seed_and_lookup(self):
        db = app.DB
        self.assertEqual((db.faculties.size, db.students.size, len(db.restaurants.inorder()),
                          sum(len(r.menu.inorder()) for _, r in db.restaurants.inorder()), len(db.orders.inorder())),
                         (6, 25, 10, 40, 50))
        self.assertIn('Order 30', app.get_order_details(30))
        self.assertEqual(app.get_order_details(70), 'No order was found')
        self.assert_consistent()

    def test_student_validation(self):
        self.assertFalse(app.add_student(1, 'A', 'B', 'F1')[0])
        self.assertFalse(app.add_student(26, 'A', 'B', 'F99')[0])
        self.assertTrue(app.add_student(26, 'A', 'B', 'Faculty 1')[0])
        self.assertTrue(app.remove_student(26)[0])
        self.assertFalse(app.remove_student(26)[0])

    def test_order_and_cancel(self):
        oid, _ = app.add_order(1, 'D1', '09:00')
        self.assertEqual(oid, 51)
        self.assertIn(oid, app.DB.orders_by_student[1])
        self.assertEqual(app.pickup_point(oid), 'F1')
        self.assertTrue(app.cancel_order(oid)[0])
        self.assertFalse(app.cancel_order(oid)[0])
        new, _ = app.add_order(1, 'D1')
        self.assertEqual(new, 52)
        self.assert_consistent()

    def test_order_validation_and_window(self):
        for student, dish, time in ((999, 'D1', '10:00'), (1, 'D999', '10:00'), (1, 'D1', '08:59'),
                                    (1, 'D1', '11:00'), (1, 'D1', 'wrong')):
            self.assertIsNone(app.add_order(student, dish, time)[0])
        self.assertIsNotNone(app.add_order(1, 'D1', '10:59')[0])
        self.assert_consistent()

    def test_cascade_student(self):
        oids = list(app.DB.orders_by_student[13])
        self.assertTrue(app.remove_student(13)[0])
        self.assertIsNone(app.DB.students.get(13))
        self.assertTrue(all(app.DB.orders.find(oid) is None for oid in oids))
        self.assert_consistent()

    def test_restaurant_removal_guard(self):
        self.assertFalse(app.remove_restaurant('R2')[0])
        self.assertFalse(app.remove_restaurant('missing')[0])
        self.assertTrue(app.add_restaurant('R11', 'Demo', 'Meals')[0])
        self.assertFalse(app.add_restaurant('R11', 'Demo', 'Meals')[0])
        self.assertTrue(app.add_dish('D41', 'Dessert', 10, 'R11'))
        self.assertTrue(app.remove_restaurant('R11')[0])
        self.assertIn('not found', app.find_dish('D41'))
        self.assert_consistent()

    def test_dish_validation_and_guard(self):
        self.assertFalse(app.add_dish('D1', 'Duplicate', 1, 'R2'))
        self.assertFalse(app.add_dish('D41', 'Invalid', -1, 'R1'))
        self.assertFalse(app.add_dish('D41', 'Invalid', 1, 'R99'))
        self.assertFalse(app.remove_dish('R1', 'D1'))
        self.assertTrue(app.add_dish('D41', 'Dessert', 1, 'R1'))
        self.assertIn('D41', app.find_cheapest_dish('R1'))
        self.assertTrue(app.remove_dish('R1', 'D41'))
        self.assert_consistent()

    def test_faculty_removal_after_merge(self):
        # Force a low-value pickup point and then remove its original faculty.
        app.merge_pickup_points(10000)
        self.assertTrue(app.remove_faculty('F1'))
        self.assertFalse(app.remove_faculty('F1'))
        self.assertFalse(app.add_faculty('F0', 'Faculty 2'))
        self.assertTrue(app.add_faculty('F0', 'Administration'))
        self.assert_consistent()

    def test_merge_no_repeated_moves_or_value_loss(self):
        before = sum(app.faculty_order_totals().values())
        moves = app.merge_pickup_points(10000)
        self.assertTrue(moves)
        moved = [oid for _, _, oids in moves for oid in oids]
        self.assertEqual(len(moved), len(set(moved)))
        self.assertEqual(before, sum(app.faculty_order_totals().values()))
        for _, target, oids in moves:
            self.assertTrue(all(app.pickup_point(oid) == target for oid in oids))
        self.assert_consistent()

    def test_reports(self):
        self.assertEqual(sum(app.faculty_order_totals().values()), sum(o.price for _, o in app.DB.orders.inorder()))
        self.assertEqual(sum(app.count_orders_by_faculty(fid) for fid, _ in app.DB.faculties.items()), 50)
        self.assertEqual(len(app.restaurant_menu('R1')), 4)
        self.assertEqual(len(app.orders_by_student(1)), 2)
        self.assertIn('ILS', app.orders_by_restaurant('R1'))
        self.assertIn('50 active orders', app.total_orders_count())

    def test_close_shift(self):
        self.assertTrue(app.close_shift_delete_all_orders())
        self.assertEqual(app.DB.orders.inorder(), [])
        self.assert_consistent()
        self.assertTrue(app.close_shift_delete_all_orders())
        oid, _ = app.add_order(1, 'D1')
        self.assertEqual(oid, 51)
        self.assert_consistent()


if __name__ == '__main__':
    unittest.main()
