

import mysql.connector
mydb = mysql.connector.connect(
  host="localhost",
  user="root",
  password="",
  database="mahesh_multispeciality_hospital"
)
print(mydb)
mycursor = mydb.cursor()
    # mycursor.execute("show databases")
    # for x in mycursor:
    #   print(x)
mycursor = mydb.cursor()

mycursor.execute("SELECT * FROM Doctors")

for row in mycursor.fetchall():
    print(row)

mydb.close()
   
