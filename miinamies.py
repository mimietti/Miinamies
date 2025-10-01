
import random
import msvcrt
import os
import collections

SIZE = None
MINES = None  # Lasketaan dynaamisesti
MIINE_RATIO = 0.2  # Oletus, mutta asetetaan mainissa

def create_board():
    board = [[0 for _ in range(SIZE)] for _ in range(SIZE)]
    mines = set()
    forbidden = {(0, 0), (SIZE-1, SIZE-1)}
    total_cells = SIZE * SIZE
    global MINES
    MINES = max(1, int(total_cells * MIINE_RATIO))
    while True:
        mines = set()
        while len(mines) < MINES:
            x = random.randint(0, SIZE-1)
            y = random.randint(0, SIZE-1)
            if (x, y) in forbidden:
                continue
            mines.add((x, y))
        # Tarkista lähtöpisteen ympärillä olevat miinat
        start_adjacent = 0
        for dy in [-1, 0, 1]:
            for dx in [-1, 0, 1]:
                if dx == 0 and dy == 0:
                    continue
                nx, ny = 0 + dx, 0 + dy
                if 0 <= nx < SIZE and 0 <= ny < SIZE:
                    if (nx, ny) in mines:
                        start_adjacent += 1
        if start_adjacent <= 1:
            break
    for (x, y) in mines:
        board[y][x] = -1
    for y in range(SIZE):
        for x in range(SIZE):
            # Lasketaan ympärillä olevat miinat:
            # Käydään läpi kaikki viereiset ruudut (myös kulmat, eli 8 ruutua ympärillä).
            # Jokaisesta ruudusta katsotaan, onko siinä miina (arvo -1).
            # Teoriassa yhdellä ruudulla voi olla enintään 8 miinaa ympärillään (jos kaikki viereiset ruudut ovat miinoja).
            # Tämä on mahdollista vain, jos ruutu ei ole reunalla tai kulmassa. Kulmissa ja reunoilla maksimimäärä on pienempi.
            if board[y][x] == -1:
                continue
            count = 0
            for dy in [-1, 0, 1]:
                for dx in [-1, 0, 1]:
                    ny, nx = y + dy, x + dx
                    if 0 <= ny < SIZE and 0 <= nx < SIZE:
                        if board[ny][nx] == -1:  # vain miina
                            count += 1
            board[y][x] = count
    # Varmistetaan, että reitti on mahdollinen (A* tai BFS)
    if not is_path_possible(board):
        return create_board()  # uusi yritys
    return board, mines

def is_path_possible(board):
    start = (0, 0)
    goal = (SIZE-1, SIZE-1)
    queue = collections.deque([start])
    visited = set([start])
    while queue:
        x, y = queue.popleft()
        if (x, y) == goal:
            return True
        for dx, dy in [(-1,0),(1,0),(0,-1),(0,1)]:
            nx, ny = x+dx, y+dy
            if 0 <= nx < SIZE and 0 <= ny < SIZE:
                if board[ny][nx] != -1 and (nx, ny) not in visited:
                    visited.add((nx, ny))
                    queue.append((nx, ny))
    return False

def shortest_path_length(board):
    start = (0, 0)
    goal = (SIZE-1, SIZE-1)
    queue = collections.deque([(start, 0)])
    visited = set([start])
    while queue:
        (x, y), dist = queue.popleft()
        if (x, y) == goal:
            return dist
        for dx, dy in [(-1,0),(1,0),(0,-1),(0,1)]:
            nx, ny = x+dx, y+dy
            if 0 <= nx < SIZE and 0 <= ny < SIZE:
                if board[ny][nx] != -1 and (nx, ny) not in visited:
                    visited.add((nx, ny))
                    queue.append(((nx, ny), dist+1))
    return None

def print_board(board, player_pos):
    # Tulosta sarakenumerot
    print("   " + " ".join(f"{i:2}" for i in range(SIZE)))
    for y in range(SIZE):
        row = f"{y:2} "
        for x in range(SIZE):
            if (x, y) == player_pos:
                # Jos pelaaja on miinassa ja peli on ohi, näytetään pääkallo
                if board[y][x] == -3:
                    row += "� "
                else:
                    row += "🙂 "
            elif (x, y) == (SIZE-1, SIZE-1):
                row += "#  "
            elif board[y][x] == -2:
                row += "x  "  # Räjäytetty miina
            else:
                row += ".  "
        print(row)
    print()

def print_board_with_mines(board, player_pos, mines):
    print("   " + " ".join(f"{i:2}" for i in range(SIZE)))
    for y in range(SIZE):
        row = f"{y:2} "
        for x in range(SIZE):
            if (x, y) == player_pos:
                if board[y][x] == -3:
                    row += "💀 "  # Pääkallo
                else:
                    row += "🙂 "
            elif (x, y) == (SIZE-1, SIZE-1):
                row += "#  "
            elif board[y][x] == -2:
                row += "x  "  # Räjäytetty miina
            elif board[y][x] == -1:
                row += "¤  "  # Miina
            else:
                row += ".  "
        print(row)
    print()

def main():
    global SIZE
    print("Tervetuloa Miinamies-peliin!")
    print("Liiku numeronäppäimillä: 8=ylös, 9=yläoikea, 6=oikea, 3=alaoikea, 2=alas, 1=alavasen, 4=vasen, 7=ylävasen.")
    print("Hyppy: paina välilyönti. Hyppy räjäyttää yhden viereisen miinan vaarattomaksi (x), mutta et liiku ruudusta.")
    print("Pääset maaliin, kun saavut ruutuun #.")
    print()
    while True:
        try:
            inp = input("Anna ruudukon koko (esim. 9): ")
            SIZE = int(inp)
            if SIZE < 5 or SIZE > 30:
                print("Koko oltava välillä 5-30.")
                continue
            break
        except ValueError:
            print("Anna kokonaisluku!")

    # Vaikeustason kysyminen
    global MIINE_RATIO
    while True:
        vaikeus = input("Valitse vaikeustaso: Helppo (h), Vaikea (v), Tuska (t): ").strip().lower()
        if vaikeus == 'h':
            MIINE_RATIO = 0.15
            break
        elif vaikeus == 'v':
            MIINE_RATIO = 0.3
            break
        elif vaikeus == 't':
            MIINE_RATIO = 0.5
            break
        else:
            print("Vastaa h, v tai t.")

    board, mines = create_board()
    player_pos = (0, 0)
    move_count = 0
    min_path = shortest_path_length(board)
    # Hyppyjen määrä: 3 hyppyä 10x10 asti, sen jälkeen suhteessa miinojen määrään
    if SIZE <= 10:
        jumps = 3
    else:
        jumps = max(3, MINES // 10)
    print(f"Miinoja laudalla yhteensä: {MINES}\n")
    while True:
        os.system('cls')  # Tyhjennä ruutu Windowsissa
        print("Pelaajan sijainti ja pelilauta:")
        print_board(board, player_pos)
        print(f"Siirrot: {move_count}/{min_path if min_path is not None else '?'} (lyhin reitti)")
        print(f"Hyppyjä jäljellä: {jumps}")
        x, y = player_pos
        if board[y][x] == -1:
            print("Osuit miinaan! Hävisit pelin.")
            board[y][x] = -3  # Kuolema
            print("Kaikki miinat:")
            print_board_with_mines(board, player_pos, mines)
            break
        if player_pos == (SIZE-1, SIZE-1):
            print("Onneksi olkoon! Pääsit maaliin.")
            print(f"Käytit {move_count} siirtoa. Lyhin mahdollinen reitti: {min_path}")
            print("Kaikki miinat:")
            print_board_with_mines(board, player_pos, mines)
            break
        # Lasketaan miinat vain ympäröivistä ruuduista, ei pelaajan omasta ruudusta
        miinat_ymparilla = 0
        for dy in [-1, 0, 1]:
            for dx in [-1, 0, 1]:
                if dx == 0 and dy == 0:
                    continue
                nx, ny = x + dx, y + dy
                if 0 <= nx < SIZE and 0 <= ny < SIZE:
                    if board[ny][nx] == -1:
                        miinat_ymparilla += 1
        print(f"Olet ruudussa ({x}, {y}). Ympärilläsi on {miinat_ymparilla} piilotettua miinaa.")
        print("Liiku numeronäppäimillä: 8=ylös, 9=yläoikea, 6=oikea, 3=alaoikea, 2=alas, 1=ala-vasen, 4=vasen, 7=ylävasen. Hyppy: välilyönti")
        key_byte = msvcrt.getch()
        # ESC-näppäin (koodi 27)
        if key_byte == b'\x1b':
            print("Peli lopetettu ESC-näppäimellä.")
            break
        key = key_byte.decode('latin-1')
        new_pos = None
        moves = {
            '8': (0, -1),   # ylös
            '9': (1, -1),   # yläviistoon oikea
            '6': (1, 0),    # oikea
            '3': (1, 1),    # alaviistoon oikea
            '2': (0, 1),    # alas
            '1': (-1, 1),   # alaviistoon vasen
            '4': (-1, 0),   # vasen
            '7': (-1, -1)   # yläviistoon vasen
        }
        if key == ' ' and jumps > 0:
            # Hyppy: räjäytetään satunnainen viereinen miina
            adjacent_mines = []
            for dy in [-1, 0, 1]:
                for dx in [-1, 0, 1]:
                    if dx == 0 and dy == 0:
                        continue
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < SIZE and 0 <= ny < SIZE:
                        if board[ny][nx] == -1:
                            adjacent_mines.append((nx, ny))
            if adjacent_mines:
                rx, ry = random.choice(adjacent_mines)
                board[ry][rx] = -2  # Räjäytetty miina
                mines.discard((rx, ry))
                print(f"Räjäytit miinan ruudussa ({rx}, {ry})!")
                jumps -= 1
                # Päivitetään ympärillä olevien miinojen määrä kaikille ruuduille
                for y2 in range(SIZE):
                    for x2 in range(SIZE):
                        if board[y2][x2] == -1 or board[y2][x2] == -2:
                            continue
                        count = 0
                        for dy2 in [-1, 0, 1]:
                            for dx2 in [-1, 0, 1]:
                                ny2, nx2 = y2 + dy2, x2 + dx2
                                if 0 <= ny2 < SIZE and 0 <= nx2 < SIZE:
                                    if board[ny2][nx2] == -1:
                                        count += 1
                        board[y2][x2] = max(0, count)
            else:
                print("Ei viereisiä miinoja räjäytettäväksi!")
        elif key in moves:
            dx, dy = moves[key]
            nx, ny = x + dx, y + dy
            if 0 <= nx < SIZE and 0 <= ny < SIZE:
                new_pos = (nx, ny)
            else:
                print("Et voi liikkua ruudukon ulkopuolelle!")
        else:
            print("Virheellinen siirto!")
        if new_pos and new_pos != player_pos:
            player_pos = new_pos
            move_count += 1

    # Pelin jälkeen kysytään, haluaako pelata uudelleen
    while True:
        uudelleen = input("Haluatko pelata uuden pelin? (k/e): ").strip().lower()
        if uudelleen == 'k':
            main()
            break
        elif uudelleen == 'e':
            print("Kiitos pelaamisesta!")
            break
        else:
            print("Vastaa 'k' (kyllä) tai 'e' (ei).")

if __name__ == "__main__":
    main()
