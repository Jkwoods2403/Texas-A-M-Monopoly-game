# By submitting this assignment, I agree to the following:
# "Aggies do not lie, cheat, or steal, or tolerate those who do"
# "I have not given or received any unauthorized aid on this assignment."
#
# Names: jacob woods
# Rehaan Menon
# Noah Goerlich
# Luke Bowen
# Section: 565
# Assignment: Week 6 Team Lab
# Date: 30/09/2025


#Making the rules
print("Here are the rules:")
print("Enter a coordinate on the board by using 2 numbers in the format row,column Ex: 12")
print("If you choose a coordinate thats already taken, you will be asked to choose again.")




# Making the game board
count = 0
row_list = [" ", "1", "2", "3", "4", "5", "6", "7", "8", "9"]
colum_list = [
    ["1", ".", ".", ".", ".", ".", ".", ".", ".", "."],
    ["2", ".", ".", ".", ".", ".", ".", ".", ".", "."],
    ["3", ".", ".", ".", ".", ".", ".", ".", ".", "."],
    ["4", ".", ".", ".", ".", ".", ".", ".", ".", "."],
    ["5", ".", ".", ".", ".", ".", ".", ".", ".", "."],
    ["6", ".", ".", ".", ".", ".", ".", ".", ".", "."],
    ["7", ".", ".", ".", ".", ".", ".", ".", ".", "."],
    ["8", ".", ".", ".", ".", ".", ".", ".", ".", "."],
    ["9", ".", ".", ".", ".", ".", ".", ".", ".", "."]
]

# initial board print
for i in range(len(row_list)):
    print(row_list[i], end=" ")
print()
for i in range(len(colum_list)):
    for j in range(len(colum_list[i])):
        print(colum_list[i][j], end=" ")
    print()
    
    
#Defining the dots 
white_char = chr(9675)
black_char = chr(9679)

#Switching turns
if count % 2 == 0:
    user_input = input("Black's turn. Enter a coordinate (EX: 39) or 'stop': ")
    if len(user_input) > 2 :
         print("invalid")
         user_input = input("Black's turn. Enter a coordinate (EX: 39) or 'stop': ")

else:
    user_input = input("Black's turn. Enter a coordinate (EX: 39) or 'stop': ")
    if len(user_input) > 2 :
        print("invalid")
        user_input = input("Black's turn. Enter a coordinate (EX: 39) or 'stop': ")

# game loop 
while user_input != "stop":
    # seperates the letters to colum and row
    row = int(user_input[0])
    column = int(user_input[1])
    
    # inserts the right character
    if colum_list[row - 1][column] == ".":
        if count % 2 == 0:
            colum_list[row - 1][column] = black_char
        else:
            colum_list[row - 1][column] = white_char
        count += 1

        # reprint board
        for i in range(len(row_list)):
            print(row_list[i], end=" ")
        print()
        for i in range(len(colum_list)):
            for j in range(len(colum_list[i])):
                print(colum_list[i][j], end=" ")
            print()

    # next prompt
    if count % 2 == 0:
        user_input = input("Black's turn. Enter a coordinate (EX: 39) or 'stop': ")
        if len(user_input) > 2 :
            print("invalid")
            user_input = input("Black's turn. Enter a coordinate (EX: 39) or 'stop': ")
    else:
        user_input = input("Black's turn. Enter a coordinate (EX: 39) or 'stop': ")
        if len(user_input) > 2 :
            print("invalid")
            user_input = input("Black's turn. Enter a coordinate (EX: 39) or 'stop': ")


    
    