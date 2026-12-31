import json

students = {
    'student1':{"name":"Alice", "rollno":123, "percentage":85.6},
    'student2':{"name":"slice", "rollno":124, "percentage":90.6},
    'student3':{"name":"blice", "rollno":125, "percentage":84.6}
}

print(students)
print(type(students))

#dump
'''with open("student_data.json",'x') as fh:
    json.dump(students,fh,indent=4)'''
    
#load

'''with open("student_data.json",'r') as fh:
    data=json.load(fh)

print(data)
print(type(data))'''

# Update
# read old data from json file
with open("student_data.json",'r') as fh:
    data=json.load(fh)

data.update(students)

#dump : write updated data in json file

with open("student_data.json",'w') as fh:
    json.dump(data,fh,indent=4)