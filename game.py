"""
Heuristic explanation:
The heuristic gives points to the computer for small boards it has won,
and removes points for small boards won by the human player.
It also checks possible winning lines on the big board.
If only the computer can still complete a line, the score increases.
If only the human can still complete a line, the score decreases.
A higher score means a better state for the computer,
and a lower score means a better state for the human player.
"""

# ------------------------------------------------------------------------------------------#


import copy
VIC=10**20 #The value of a winning board (for max) 
LOSS=-VIC #The value of a losing board (for max)
TIE=0 #The value of a tie
SIZE=3 #The length of a winning sequence
COMPUTER=SIZE+1 #Marks the computer's cells on the board
HUMAN=1 #Marks the human's cells on the board
SMALL_TIE = 2  # Marks a small board that ended in a tie

'''
The state of the game is represented by a list of 6 items:
0. The game board - a 9x9 matrix. Empty cells = 0,
   the computer's cells = COMPUTER and the human's cells = HUMAN.
1. The heuristic value of the state.
2. Who's turn is it: HUMAN or COMPUTER.
3. Number of empty cells on the full board.
4. The status of the 9 small boards:
   0 = open, COMPUTER = computer won, HUMAN = human won, SMALL_TIE = tie.
5. The small board that must be played next.
   -1 means the player may choose any open small board.
'''


def create():
#Returns an empty board. The human plays first.
  board = []
  for i in range(9): 
    # Create one empty row
    board = board + [9*[0]]
  # 0 means the small board is still open.
  smallBoards = 9*[0]
  #State:
  # board, heuristic value, current player, empty cells,
  # small boards status, next required board, (-1 means there is no required small board yet).
  return [board,0.00001,HUMAN,81,smallBoards,-1]

def value(s):
#Returns the heuristic value of s
    return s[1]


# Prints the 9x9 board in a clear form.
# X is the computer, O is the human player.
# Empty cells are shown as numbers, so the user can choose a move.
# Lines are printed between the small boards.
# If the game is over, the result is printed.
def printState(s):

    # Empty cells are printed as numbers for the user's input.
    board = s[0]

    print()
    for r in range(9):
        row = []

        for c in range(9):
            if board[r][c] == COMPUTER:
                row.append(" X")
            elif board[r][c] == HUMAN:
                row.append(" O")
            else:
                # Number of the empty cell
                row.append(f"{r * 9 + c:2}")  

        # Print 3 small boards in one row
        print(" ".join(row[0:3]) + " | " +
              " ".join(row[3:6]) + " | " +
              " ".join(row[6:9]))

        # Separate the small board rows
        if r == 2 or r == 5:
            print("---------+-----------+---------")

    print()

    # Print the result if the game is over
    if value(s) == VIC:
        print("I won!")
    elif value(s) == LOSS:
        print("You Won!")
    elif value(s) == TIE:
        print("It's a TIE")
   

def isFinished(s):
#Seturns True iff the game ended
    return s[1] in [LOSS, VIC, TIE]

def isHumTurn(s):
#Returns True iff it the human's turn to play
    return s[2]==HUMAN

def whoIsFirst(s):
#The user decides who plays first
    if int(input("Who plays first? 1-me / anything else-you. : "))==1:
        s[2]=COMPUTER
    else:
        s[2]==HUMAN


# Checks a sequence of 3 cells on the big 9x9 board.
# Returns VIC for 3 X's, LOSS for 3 O's,
# 1 for an open computer sequence, -1 for an open human sequence,
# otherwise 0.
def checkSeq(s,r1,c1,r2,c2):

    # If the end cell is outside the board, the sequence is illegal
    if r2 < 0 or c2 < 0 or r2 >= len(s[0]) or c2 >= len(s[0][0]):
        return 0

    # The step between cells in the sequence
    dr = (r2 - r1) // (SIZE - 1)
    dc = (c2 - c1) // (SIZE - 1)

    seq_sum = 0

    # Add the values of the 3 cells
    for i in range(SIZE):
        seq_sum += s[0][r1 + i * dr][c1 + i * dc]

    # A full sequence of computer marks
    if seq_sum == COMPUTER * SIZE:
        return VIC

    # A full sequence of human marks
    if seq_sum == HUMAN * SIZE:
        return LOSS

    # Only human marks and empty cells
    if seq_sum > 0 and seq_sum < COMPUTER:
        return -1

    # Only computer marks and empty cells
    if seq_sum > 0 and seq_sum % COMPUTER == 0:
        return 1

    return 0

# Helper function: checks the status of one small board.
def checkSmallBoard(s, boardNum):

    #Find the top-left cell of the small board
    startRow = (boardNum // 3) * 3
    startCol = (boardNum % 3) * 3

    # Check the 3 rows
    for r in range(startRow, startRow + 3):
        result = checkSeq(s, r, startCol, r, startCol + 2)
        if result == VIC:
            return COMPUTER
        if result == LOSS:
            return HUMAN

    # Check the 3 columns
    for c in range(startCol, startCol + 3):
        result = checkSeq(s, startRow, c, startRow + 2, c)
        if result == VIC:
            return COMPUTER
        if result == LOSS:
            return HUMAN

    # Check the 2 diagonals
    result = checkSeq(s, startRow, startCol, startRow + 2, startCol + 2)
    if result == VIC:
        return COMPUTER
    if result == LOSS:
        return HUMAN

    result = checkSeq(s, startRow, startCol + 2, startRow + 2, startCol)
    if result == VIC:
        return COMPUTER
    if result == LOSS:
        return HUMAN

    # Check if the small board is full
    for r in range(startRow, startRow + 3):
        for c in range(startCol, startCol + 3):
            if s[0][r][c] == 0:
                return 0

    return SMALL_TIE

# Helper function: checks if someone won the big board.
def checkBigBoard(s):

    smallBoards = s[4]  # Status of the 9 small boards

    # All possible winning lines on the big board
    winningLines = [
        [0, 1, 2], [3, 4, 5], [6, 7, 8],  # Rows
        [0, 3, 6], [1, 4, 7], [2, 5, 8],  # Columns
        [0, 4, 8], [2, 4, 6]              # Diagonals
    ]

    # Check every possible winning line
    for line in winningLines:
        firstBoard = smallBoards[line[0]]

        # Check if the computer won this line
        if firstBoard == COMPUTER:
            if smallBoards[line[1]] == COMPUTER and smallBoards[line[2]] == COMPUTER:
                return VIC

        # Check if the human won this line
        if firstBoard == HUMAN:
            if smallBoards[line[1]] == HUMAN and smallBoards[line[2]] == HUMAN:
                return LOSS

    # No one won the big board
    return None


# Helper function: gives a heuristic value to a non-final state.
def evaluateState(s):

    score = 0
    smallBoards = s[4]

    # Give points for small boards that were already won
    for boardStatus in smallBoards:
        if boardStatus == COMPUTER:
            score += 100
        elif boardStatus == HUMAN:
            score -= 100

    #All possible winning lines on the big board
    winningLines = [
        [0, 1, 2], [3, 4, 5], [6, 7, 8],  # Rows
        [0, 3, 6], [1, 4, 7], [2, 5, 8],  # Columns
        [0, 4, 8], [2, 4, 6]              # Diagonals
    ]

    #cehck open winning chances on the big board
    for line in winningLines:
        computerCount = 0
        humanCount = 0

        for boardNum in line:
            if smallBoards[boardNum] == COMPUTER:
                computerCount += 1
            elif smallBoards[boardNum] == HUMAN:
                humanCount += 1

        #Only the computer can still complete this line
        if humanCount == 0:
            score += computerCount * 20

        #Only the human can still complete this line
        if computerCount == 0:
            score -= humanCount * 20
    
    #Avoid 0, because 0 is used for a real tie
    if score == TIE:
        return 0.00001

    return score




# Makes a move and updates the game state.
def makeMove(s, r, c):

    currentPlayer = s[2]

    # Put the player's mark on the board
    s[0][r][c] = currentPlayer
    s[3] -= 1
    
    #Find which small board was played
    boardNum = (r // 3) * 3 + (c // 3)

    #Update the small board status
    s[4][boardNum] = checkSmallBoard(s, boardNum)

    #Check if someone won the big board
    gameResult = checkBigBoard(s)
    if gameResult is not None:
        s[1] = gameResult
        return

    #Check if all small boards are closed
    if 0 not in s[4]:
        s[1] = TIE
        return

    #Update the heuristic value of the state
    s[1] = evaluateState(s)

    #Find the small board for the next player
    nextBoard = (r % 3) * 3 + (c % 3)

    #If that board is already closed, the next player may choose any open board
    if s[4][nextBoard] != 0:
        s[5] = -1
    else:
        s[5] = nextBoard

    #Switch turns
    s[2] = COMPUTER + HUMAN - s[2]


#Reads, checks, and makes the human player's move.
def inputMove(s):

    printState(s)

    #Show where the player is allowed to play
    if s[5] == -1:
        print("You may play in any open small board.")
    else:
        print("You must play in small board:", s[5])

    validMove = False

    while not validMove:
        move = int(input("Enter your next move: "))

        # Convert the cell number to row and column
        r = move // 9
        c = move % 9

        # Find which small board the chosen cell belongs to
        boardNum = (r // 3) * 3 + (c // 3)

        # Check if the number is outside the big board
        if move < 0 or move > 80:
            print("Illegal move.")

        # Check if the chosen cell is already taken
        elif s[0][r][c] != 0:
            print("Illegal move.")

        # Check if this small board is already closed
        elif s[4][boardNum] != 0:
            print("Illegal move.")

        # Check if the player must play in another small board
        elif s[5] != -1 and boardNum != s[5]:
            print("Illegal move.")

        else:
            validMove = True
            makeMove(s, r, c)
        

#Returns a list of all legal next states.
def getNext(s):

    nextStates = []

    #If there is no required small board,
    #check every open small board
    if s[5] == -1:
        boardsToCheck = range(9)
    else:
        #Otherwise, check only the required small board
        boardsToCheck = [s[5]]

    #Go over every allowed small board
    for boardNum in boardsToCheck:

        #Skip small boards that are already closed
        if s[4][boardNum] != 0:
            continue

        #Find the top-left cell of this small board
        startRow = (boardNum // 3) * 3
        startCol = (boardNum % 3) * 3

        #Check every cell inside the small board
        for r in range(startRow, startRow + 3):
            for c in range(startCol, startCol + 3):

                #Create a new state for every legal move
                if s[0][r][c] == 0:
                    #Copy the current state before trying this possible move
                    newState = copy.deepcopy(s)
                    makeMove(newState, r, c)
                    nextStates += [newState]

    return nextStates
    
