import pymysql


def connect_database():
	return pymysql.connect(
		host="localhost",
		user="root",
		password="",
		database="workshopdb1",
		charset="utf8mb4",
	)


def create_employee_table(connection):
	with connection.cursor() as cursor:
		cursor.execute(
			"""
			CREATE TABLE IF NOT EXISTS employees (
				empid VARCHAR(20) PRIMARY KEY,
				name VARCHAR(100) NOT NULL,
				salary DECIMAL(10, 2) NOT NULL
			)
			"""
		)
	connection.commit()


def insert_employees(connection):
	records = []
	for i in range(3):
		print("Enter details for employee", i + 1)
		empid = input("Emp ID: ")
		name = input("Name: ")
		salary = float(input("Salary: "))
		records.append((empid, name, salary))

	try:
		with connection.cursor() as cursor:
			cursor.executemany(
				"INSERT INTO employees (empid, name, salary) VALUES (%s, %s, %s)",
				records,
			)
		connection.commit()
	except pymysql.MySQLError:
		connection.rollback()
		raise


def display_employees(connection):
	print("\nAll employee records:")
	with connection.cursor() as cursor:
		cursor.execute("SELECT empid, name, salary FROM employees ORDER BY empid")
		for employee in cursor.fetchall():
			print({"empid": employee[0], "name": employee[1], "salary": employee[2]})


def search_employee(connection):
	search_id = input("\nEnter employee ID to search: ")
	with connection.cursor() as cursor:
		cursor.execute(
			"SELECT empid, name, salary FROM employees WHERE empid = %s",
			(search_id,),
		)
		employee = cursor.fetchone()
	if employee:
		print(
			"Employee found:",
			{"empid": employee[0], "name": employee[1], "salary": employee[2]},
		)
	else:
		print("Employee not found")


def main():
	connection = connect_database()
	try:
		create_employee_table(connection)
		while True:
			print("\nEmployee Menu")
			print("1. Insert 3 employee records")
			print("2. Display all employee records")
			print("3. Search employee by ID")
			print("4. Exit")
			ch = input("Enter your choice: ")

			if ch == "1":
				insert_employees(connection)
			elif ch == "2":
				display_employees(connection)
			elif ch == "3":
				search_employee(connection)
			elif ch == "4":
				print("Goodbye!")
				break
			else:
				print("Invalid choice!!!!!!!")
	finally:
		connection.close()


if __name__ == "__main__":
	try:
		main()
	except pymysql.MySQLError as error:
		print("Database error:", error)
 