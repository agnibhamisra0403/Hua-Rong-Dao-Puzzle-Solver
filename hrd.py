import argparse
import sys
import heapq

#====================================================================================

char_single = '2'

class Piece:
    """
    This represents a piece on the Hua Rong Dao puzzle.
    """

    def __init__(self, is_2_by_2, is_single, coord_x, coord_y, orientation):
        """
        :param is_2_by_2: True if the piece is a 2x2 piece and False otherwise.
        :type is_2_by_2: bool
        :param is_single: True if this piece is a 1x1 piece and False otherwise.
        :type is_single: bool
        :param coord_x: The x coordinate of the top left corner of the piece.
        :type coord_x: int
        :param coord_y: The y coordinate of the top left corner of the piece.
        :type coord_y: int
        :param orientation: The orientation of the piece (one of 'h' or 'v') 
            if the piece is a 1x2 piece. Otherwise, this is None
        :type orientation: str
        """

        self.is_2_by_2 = is_2_by_2
        self.is_single = is_single
        self.coord_x = coord_x
        self.coord_y = coord_y
        self.all_coordinates = []
        self.orientation = orientation
        self.set_coords(coord_x, coord_y)

    def set_coords(self, coord_x, coord_y): # doesnt check validity
        """
        Move the piece to the new coordinates. 

        :param coord: The new coordinates after moving.
        :type coord: int
        """

        self.coord_x = coord_x
        self.coord_y = coord_y
        if self.is_2_by_2:
            self.all_coordinates = [(coord_x, coord_y), (coord_x + 1, coord_y), 
                                    (coord_x, coord_y + 1), (coord_x + 1, coord_y + 1)]
        elif self.is_single:
            self.all_coordinates = [(coord_x, coord_y)]
        elif self.orientation == 'h':
            self.all_coordinates = [(coord_x, coord_y), (coord_x + 1, coord_y)]
        elif self.orientation == 'v':
            self.all_coordinates = [(coord_x, coord_y), (coord_x, coord_y + 1)]

    def __repr__(self):
        return '{} {} {} {} {}'.format(self.is_2_by_2, self.is_single, \
            self.coord_x, self.coord_y, self.orientation)

class Board:
    """
    Board class for setting up the playing board.
    """
    pieces: [Piece] # list of pieces on the board
    one_by_one_pieces: [Piece] # list of 1x1 pieces on the board
    two_by_two_pieces: [Piece] # the 2x2 piece on the board
    h_pieces: [Piece] # list of 1x2 horizontal pieces on the board
    v_pieces: [Piece] # list of 1x2 vertical pieces on the board

    def __init__(self, height, pieces):
        """
        :param pieces: The list of Pieces
        :type pieces: List[Piece]
        """
        self.one_by_one_pieces = []
        self.two_by_two_pieces = []
        self.h_pieces = []
        self.v_pieces = []
        self.pieces = pieces

        for piece in pieces:
            if piece.is_2_by_2:
                self.two_by_two_pieces.append(piece)
            elif piece.is_single:
                self.one_by_one_pieces.append(piece)
            else:
                if piece.orientation == 'h':
                    self.h_pieces.append(piece)
                elif piece.orientation == 'v':
                    self.v_pieces.append(piece)

        self.width = 4
        self.height = height


        # self.grid is a 2-d (size * size) array automatically generated
        # using the information on the pieces when a board is being created.
        # A grid contains the symbol for representing the pieces on the board.
        self.grid = []
        self.__construct_grid() 

        self.blanks = [] 

    # customized eq for object comparison.
    def __eq__(self, other):
        if isinstance(other, Board):
            return self.grid == other.grid
        return False


    def __construct_grid(self):
        """
        Called in __init__ to set up a 2-d grid based on the piece location information.

        """

        for i in range(self.height):
            line = []
            for j in range(self.width):
                line.append('.')
            self.grid.append(line)

        for piece in self.pieces:
            if piece.is_2_by_2:
                self.grid[piece.coord_y][piece.coord_x] = '1'
                self.grid[piece.coord_y][piece.coord_x + 1] = '1'
                self.grid[piece.coord_y + 1][piece.coord_x] = '1'
                self.grid[piece.coord_y + 1][piece.coord_x + 1] = '1'
            elif piece.is_single:
                self.grid[piece.coord_y][piece.coord_x] = char_single
            else:
                if piece.orientation == 'h':
                    
                    try:
                        self.grid[piece.coord_y][piece.coord_x] = '<'
                        self.grid[piece.coord_y][piece.coord_x + 1] = '>'
                    except IndexError:
                        print("something")
                elif piece.orientation == 'v':
                    self.grid[piece.coord_y][piece.coord_x] = '^'
                    self.grid[piece.coord_y + 1][piece.coord_x] = 'v'
      
    def display(self):
        """
        Print out the current board.

        """
        for i, line in enumerate(self.grid):
            for ch in line:
                print(ch, end='')
            print()
    
    def check_valdity(self, piece: Piece, move_x: int, move_y: int)->bool:
        """
        cheks wheter or not moving the piece by move_x and move_y amount is valid
        """
        positions_list = []
        for pos in piece.all_coordinates:
            new_x = pos[0] + move_x
            new_y = pos[1] + move_y
            if new_x < 0 or new_x >= self.width or new_y < 0 or new_y >= self.height:
                return False
            positions_list.append((new_x, new_y))

        current = piece.all_coordinates.copy()
        for (new_x, new_y) in positions_list:
            if (new_x, new_y) not in current and self.grid[new_y][new_x] != '.':
                return False
            
        return True

    def move(self, piece: Piece, move_x: int, move_y: int):
        if self.check_valdity(piece, move_x, move_y):
            self.remove_old_piece(piece)
            piece.set_coords(piece.coord_x + move_x, piece.coord_y + move_y)
            if piece.is_2_by_2:
                self.grid[piece.coord_y][piece.coord_x] = '1'
                self.grid[piece.coord_y][piece.coord_x + 1] = '1'
                self.grid[piece.coord_y + 1][piece.coord_x] = '1'
                self.grid[piece.coord_y + 1][piece.coord_x + 1] = '1'
            elif piece.is_single:
                self.grid[piece.coord_y][piece.coord_x] = char_single
            elif piece.orientation == 'v':
                self.grid[piece.coord_y][piece.coord_x] = '^'
                self.grid[piece.coord_y + 1][piece.coord_x] = 'v'
            elif piece.orientation == 'h':
                self.grid[piece.coord_y][piece.coord_x] = '<'
                self.grid[piece.coord_y][piece.coord_x + 1] = '>'

    def remove_old_piece(self, piece: Piece):
        for (x, y) in piece.all_coordinates:
            self.grid[y][x] = '.'    
        

class State:
    """
    State class wrapping a Board with some extra current state information.
    Note that State and Board are different. Board has the locations of the pieces. 
    State has a Board and some extra information that is relevant to the search: 
    heuristic function, f value, current depth and parent.
    """

    def __init__(self, goal, board, hfn, f, depth, parent=None):
        """
        :param board: The board of the state.
        :type board: Board
        :param hfn: The heuristic function.
        :type hfn: Optional[Heuristic]
        :param f: The f value of current state.
        :type f: int
        :param depth: The depth of current state in the search tree.
        :type depth: int
        :param parent: The parent of current state.
        :type parent: Optional[State]
        """
        self.board = board
        self.hfn = hfn

        self.depth = depth
        self.parent = parent
        self.goal = goal
        self.successors = [] # list of successor states
        self.f = hfn(board, goal) + depth
    
    def get_successors(self):
        """
        Generate all possible successor states from the current state.
        """
        moves = [(0, 1), (0, -1), (1, 0), (-1, 0)] # down, up, right, left
        for piece in self.board.pieces:
            for (move_x, move_y) in moves:
                if self.board.check_valdity(piece, move_x, move_y):
                    pieces_copy = self.board.pieces.copy()
                    pieces_copy.remove(piece)
                    updated_piece = Piece(piece.is_2_by_2, piece.is_single, 
                                          piece.coord_x, piece.coord_y, piece.orientation)
                    updated_piece.set_coords(piece.coord_x + move_x, piece.coord_y + move_y)
                    pieces_copy.append(updated_piece)
                    updated_board = Board(self.board.height, pieces_copy)
                    updated_state = State(self.goal, updated_board, self.hfn, 0, self.depth + 1, self)
                    self.successors.append(updated_state)


def read_from_file(filename):
    """
    Load initial board from a given file.

    :param filename: The name of the given file.
    :type filename: str
    :return: (initial_board, goal_board)
    :rtype: (Board, Board)
    """

    puzzle_file = open(filename, "r")

    line_index = 0
    pieces = []
    final_pieces = []
    final = False
    found_2by2 = False
    finalfound_2by2 = False
    height_ = 0

    for line in puzzle_file:
        height_ += 1
        if line == '\n':
            if not final:
                height_ = 0
                final = True
                line_index = 0
            continue
        if not final:  # initial board
            for x, ch in enumerate(line):
                if ch == '^':  # found vertical piece
                    pieces.append(Piece(False, False, x, line_index, 'v'))
                elif ch == '<':  # found horizontal piece
                    pieces.append(Piece(False, False, x, line_index, 'h'))
                elif ch == char_single:
                    pieces.append(Piece(False, True, x, line_index, None))
                elif ch == '1':
                    if found_2by2 == False:
                        pieces.append(Piece(True, False, x, line_index, None))
                        found_2by2 = True
        else:  # goal board
            for x, ch in enumerate(line):
                if ch == '^':  # found vertical piece
                    final_pieces.append(Piece(False, False, x, line_index, 'v'))
                elif ch == '<':  # found horizontal piece
                    final_pieces.append(Piece(False, False, x, line_index, 'h'))
                elif ch == char_single:
                    final_pieces.append(Piece(False, True, x, line_index, None))
                elif ch == '1':
                    if finalfound_2by2 == False:
                        final_pieces.append(Piece(True, False, x, line_index, None))
                        finalfound_2by2 = True
        line_index += 1

    puzzle_file.close()
    board = Board(height_, pieces)
    goal_board = Board(height_, final_pieces)
    return board, goal_board



def grid_to_string(grid):
    string = ""
    for i, line in enumerate(grid):
        for ch in line:
            string += ch
        string += "\n"
    return string


def solve_puzzle(in_file_name, out_file_name, algo):
    """
    Solve the puzzle using the given type of algorithm.

    :param in_file_name: name of file to read puzzle from (e.g. "med1.txt")
    :type in_file_name: str
    :param out_file_name: name of file to write solution to
    :type out_file_name: str
    :param algo: dfs or a_star
    :type algo: str
    """
    # read the board from the file
    board, goal_board = read_from_file(in_file_name)
    current = State(goal_board, board, heuristic_function, 0 ,0)

    if algo == 'dfs':
        dfs(out_file_name, current, goal_board)
    else:
        a_star(out_file_name, current, goal_board)

def heuristic_function(board: Board, goal: Board) -> int:
    """
    A heuristic function that uses manhattan distance
    """
    total_difference = 0

    # two_by_two pieces:
    for piece in board.two_by_two_pieces:
        current_x = piece.coord_x
        current_y = piece.coord_y
        minimum_diff = float('inf')

        copied_goal = goal.two_by_two_pieces.copy()
        for goal_piece in copied_goal:
            goal_x = goal_piece.coord_x
            goal_y = goal_piece.coord_y
            diff = abs(current_x - goal_x) + abs(current_y - goal_y)
            if diff < minimum_diff:
                minimum_diff = diff
                copied_goal.remove(goal_piece)
        total_difference += minimum_diff
    # single pieces:
    for piece in board.one_by_one_pieces:
        current_x = piece.coord_x
        current_y = piece.coord_y
        minimum_diff = float('inf')

        copied_goal = goal.one_by_one_pieces.copy()
        for goal_piece in copied_goal:
            goal_x = goal_piece.coord_x
            goal_y = goal_piece.coord_y
            diff = abs(current_x - goal_x) + abs(current_y - goal_y)
            if diff < minimum_diff:
                minimum_diff = diff
                copied_goal.remove(goal_piece)
        total_difference += minimum_diff
    # horizontal pieces:
    for piece in board.h_pieces:
        current_x = piece.coord_x
        current_y = piece.coord_y
        minimum_diff = float('inf')

        copied_goal = goal.h_pieces.copy()
        for goal_piece in copied_goal:
            goal_x = goal_piece.coord_x
            goal_y = goal_piece.coord_y
            diff = abs(current_x - goal_x) + abs(current_y - goal_y)
            if diff < minimum_diff:
                minimum_diff = diff
                copied_goal.remove(goal_piece)
        total_difference += minimum_diff
    # vertical pieces:
    for piece in board.v_pieces:
        current_x = piece.coord_x
        current_y = piece.coord_y
        minimum_diff = float('inf')

        copied_goal = goal.v_pieces.copy()
        for goal_piece in copied_goal:
            goal_x = goal_piece.coord_x
            goal_y = goal_piece.coord_y
            diff = abs(current_x - goal_x) + abs(current_y - goal_y)
            if diff < minimum_diff:
                minimum_diff = diff
                copied_goal.remove(goal_piece)
        total_difference += minimum_diff
    return total_difference

def display_outputs(state: State):
    states = []
    while state.parent:
        states.insert(0, state)
        state = state.parent
    states.insert(0, state)
    for i in states:
        i.board.display()
        print()

def dfs(out_file, start: State, goal: Board) -> bool:
    stack = [start]
    already_visited = set()

    while stack:
        current_state = stack.pop()
        row_tuples = []
        for row in current_state.board.grid:
            row_tuples.append(tuple(row))
        key = tuple(row_tuples)
        if key in already_visited:
            continue
        already_visited.add(key)

        if current_state.board == goal:
            with open(out_file, "w") as sys.stdout:
                display_outputs(current_state)
            return True
        
        current_state.get_successors()
        stack = stack + current_state.successors
    
    with open(out_file, "w") as sys.stdout:
        print("No solution\n")
    return False

def a_star(out_file, start: State, goal: Board) -> bool:
    frontier = []
    counter = 0
    frontier.append((start.f, start.depth, counter, start))
    heapq.heapify(frontier)

    already_visited = set()
    while frontier:
        a, b, c, current = heapq.heappop(frontier)
        rows = []
        for row in current.board.grid:
            row_tuple = tuple(row)
            rows.append(row_tuple)
        key = tuple(rows)
        
        if key in already_visited:
            continue
        already_visited.add(key)

        if current.board == goal:
            with open(out_file, "w") as sys.stdout:
                display_outputs(current)
            return True
        
        current.get_successors()
        for successor in current.successors:
            successor.f = successor.hfn(successor.board, goal) + successor.depth
            counter += 1
            heapq.heappush(frontier, (successor.f, successor.depth, counter, successor))
    
    with open(out_file, "w") as sys.stdout:
        print("No solution\n")
    return False

    #An example of how to write solutions to the outputfile. (This is not a correct solution, of course).
    #with open(args.outputfile, 'w') as sys.stdout:
    #    board.display()
    #    print("")
    #    goal_board.display()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--inputfile",
        type=str,
        required=True,
        help="The input file that contains the puzzles."
    )
    parser.add_argument(
        "--outputfile",
        type=str,
        required=True,
        help="The output file that contains the solution."
    )
    parser.add_argument(
        "--algo",
        type=str,
        required=True,
        choices=['astar', 'dfs'],
        help="The searching algorithm."
    )
    args = parser.parse_args()
    
    solve_puzzle(args.inputfile, args.outputfile, args.algo)

