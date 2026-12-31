import json

students = {
    'student1':{"name":"Alice", "rollno":123, "percentage":87.6},
    'student2':{"name":"slice", "rollno":124, "percentage":89.6},
    'student3':{"name":"blice", "rollno":125, "percentage":88.6}
}

print(students)
print(type(students))

#dump
'''with open("student_data.json",'x') as fh:
    json.dump(students,fh,indent=4)'''
    
#load

with open("student_data.json",'r') as fh:
    data=json.load(fh)

print(data)
print(type(data))