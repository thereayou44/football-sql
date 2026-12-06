def readfile(name:str):
    with open(name) as f:
        for line in f:
            if line.strip():
                yield line


if __name__ == '__main__':
    for line in readfile('one_to_n.py'):
        print(line, end='')