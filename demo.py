"""Run a reproducible campus-ordering demonstration using fictional data."""
import food_ordering as app


def main():
    app.reset_demo()
    print('STUDENT FOOD ORDERING SYSTEM | DEMO')
    print(app.total_orders_count())
    print('\nLookup:', app.get_order_details(30))
    print('Missing order:', app.get_order_details(70))
    print('\nFaculty totals:\n' + app.faculty_orders_summary())
    print('\n' + app.find_cheapest_dish('R7'))
    print('\nAdd student:', app.add_student(26, 'Demo', 'Student', 'F1'))
    oid, message = app.add_order(26, 'D1', '10:00')
    print(message)
    print(app.get_order_details(oid))
    print('Cancel:', app.cancel_order(oid))
    print('Remove student:', app.remove_student(26))
    print('Remove student with active orders:', app.remove_student(13))
    print('Remove restaurant with active orders:', app.remove_restaurant('R2'))
    # Simulate a lightly loaded pickup point before consolidation.
    for oid in list(app.DB.orders_by_faculty.get('F6', []))[1:]:
        app.cancel_order(oid)
    print('Pickup consolidation:', app.merge_pickup_points(100))
    print('\n' + app.total_orders_count())
    print('Close shift:', app.close_shift_delete_all_orders())
    print(app.total_orders_count())


if __name__ == '__main__':
    main()
