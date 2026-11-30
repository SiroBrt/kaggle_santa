import pandas as pd
import sys

data = pd.read_csv(sys.argv[1])


def calculate_state(init_reg, seq):
    operations = seq[2:-2].split("],[")
    reg = init_reg.copy()
    for op in operations:
        idx = [int(s) for s in op[6:].split(",")]
        match op[2]:
            case '+':
                reg[idx[2]] = int(reg[idx[0]] + reg[idx[1]])
            case '-':
                reg[idx[2]] = int(reg[idx[0]] - reg[idx[1]])
            case '*':
                reg[idx[2]] = int(reg[idx[0]] * reg[idx[1]])
            case '/':
                val1 = reg[idx[0]]
                val2 = reg[idx[1]]
                if val1 % val2 != 0:
                    raise Exception("non exact div")
                reg[idx[2]] = int(val1/val2)
    return reg


def one_op(old_reg, op):
    # op = '[""_"",n,m,l]'
    reg = old_reg.copy()
    idx = [int(s) for s in op[7:-1].split(",")]
    match op[3]:
        case '+':
            reg[idx[2]] = int(reg[idx[0]] + reg[idx[1]])
        case '-':
            reg[idx[2]] = int(reg[idx[0]] - reg[idx[1]])
        case '*':
            reg[idx[2]] = int(reg[idx[0]] * reg[idx[1]])
        case '/':
            val1 = reg[idx[0]]
            val2 = reg[idx[1]]
            if val1 % val2 != 0:
                raise Exception("non exact div")
            reg[idx[2]] = int(val1/val2)
    return reg


def str_to_list(problema):
    str_list = problema[1:-1].split(", ")
    lista = [int(s) for s in str_list]
    return lista


def update_pow_library(pow_library, priority_queue, pow_to_allocate, needed_pows):
    return


def first_n_non_present(lista, n):
    result = [i for i in range(1, n+1)]
    for i in lista:
        if i in result:
            result.remove(i)
            result.append(result[-1]+1)
    return result


def create_pow(reg, seq, power_library, pow_to_allocate, idx):
    print(f"buscando {pow_to_allocate}")
    # if base == 2:
    if True:
        if (pow_to_allocate-1) in power_library:
            registro = power_library[pow_to_allocate-1]
            return f"[\"\"+\"\",{registro},{registro},{idx}]"
    for i in range(1, 1+pow_to_allocate//2):
        pow = pow_to_allocate - i
        if pow in power_library and i in power_library:
            print("multiplying ", pow, i)
            return f"[\"\"*\"\",{power_library[pow]},{power_library[i]},{idx}]"

    print("no lo tenemos")


def binary_solver(reg, objetivos, limit):
    reg_n = len(reg)
    bin_objetivos = [bin(obj)[2:] for obj in objetivos]
    seq = "[[\"\"/\"\",0,0,0]"
    reg[0] = 1
    # next_objective = 0
    power_library = {}
    power_library[0] = 0  # power_library[n] = m => 2^n in register m

    # Take objective and see what we need to compute
    for obj_n, obj in enumerate(bin_objetivos):
        if obj_n != 0:
            restart_op = f"[\"\"-\"\",{reg_n - 1},{reg_n - 1},{reg_n - 1}]"
            seq = seq + "," + restart_op
            reg = one_op(reg, restart_op)

        print()
        print(objetivos[obj_n], "->", obj)
        pow_to_allocate = []  # a power we have to create
        idx_allocated = []  # an index we are already using for a power we need
        for pow, i in enumerate(obj[::-1]):
            if i != "0":
                if pow not in power_library.keys():
                    # we have to put the power in a register
                    pow_to_allocate.append(pow)
                else:
                    idx_allocated.append(power_library[pow])
                    adding_op = f"[\"\"+\"\",{len(reg) -
                                              1},{idx_allocated[-1]},{len(reg) - 1}]"
                    seq = seq + "," + adding_op
                    reg = one_op(reg, adding_op)

        freeable = first_n_non_present(idx_allocated, len(pow_to_allocate))
        print("En uso: ", idx_allocated)
        print("hay que encontrar 2^: ", pow_to_allocate)
        print("freeable: ", freeable)
        for i in range(len(pow_to_allocate)):
            op = create_pow(reg, seq, power_library,
                            pow_to_allocate[i], freeable[i])
            power_library[pow_to_allocate[i]] = freeable[i]

            adding_op = f"[\"\"+\"\",{len(reg) -
                                      1},{freeable[i]},{len(reg) - 1}]"
            seq = seq + "," + op + "," + adding_op
            reg = one_op(reg, op)
            reg = one_op(reg, adding_op)
            # print("sequence: ", seq)
            # print("registers: ", reg)
            # print("power_library: ", power_library)

        print(reg)

    return seq+"]"


for ex in range(data.shape[0]):
    n_registers = data["registers"][ex]
    n_registers = 30
    start = str_to_list(data["starting_values"][ex])
    init_reg = start + [0 for _ in range(n_registers-len(start))]
    objetivos = str_to_list(data["targets"][ex])
    limit = data["value_limit"][ex]
    seq = binary_solver(init_reg, objetivos, limit)
    # print(seq, init_reg)
# seq = "[[\"\"/\"\",0,0,1],[\"\"-\"\",0,1,2],[\"\"+\"\",0,2,3]]"
# reg = calculate_state(init_reg, seq)
