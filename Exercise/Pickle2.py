import pickle

students = {
    'student1':{"name":"Alice", "rollno":123, "percentage":97.6},
    'student2':{"name":"slice", "rollno":124, "percentage":96.6},
    'student3':{"name":"blice", "rollno":125, "percentage":84.6}
}

print(students)
print(type(students))

#serialization

'''with open("Student.bin", 'bw') as fh:
    for student in students:
        pickle.dump(students[student],fh)'''

#deserialization
student_90_list = []

with open("student.bin",'rb') as fh:
    while True:
        try:
            data = pickle.load(fh)
            if data['percentage'] >= 90:
                student_90_list.append(data['name'])
        except EOFError:
            print("done")
            break

print(f"student achieve 90 above percent are: {student_90_list}")