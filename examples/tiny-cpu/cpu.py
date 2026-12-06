"""A deliberately tiny, deterministic instruction machine; not a hardware emulator."""
from dataclasses import dataclass
import re


class MachineError(ValueError):
    """An instruction cannot be executed under the teaching machine's contract."""


@dataclass(frozen=True)
class State:
    pc: int
    r1: int
    ram: tuple
    halted: bool


class CPU:
    """One unsigned 8-bit register, separate instruction list and data RAM.

    Overflow raises MachineError. A failed step changes no architectural state.
    PC is an instruction index, not a byte address. HALT leaves PC on itself.
    """
    def __init__(self, program, ram):
        if not ram or any(type(x) is not int or not 0 <= x <= 255 for x in ram):
            raise MachineError('RAM must contain bytes in 0..255')
        self.program = tuple(program)
        self.ram = list(ram)
        self.pc = 0
        self.r1 = 0
        self.halted = False

    def state(self):
        return State(self.pc, self.r1, tuple(self.ram), self.halted)

    def step(self):
        if self.halted:
            raise MachineError('machine is halted')
        if not 0 <= self.pc < len(self.program):
            raise MachineError('PC outside instruction list')
        instruction = self.program[self.pc]
        if not isinstance(instruction, str):
            raise MachineError('instruction must be text')
        match = re.fullmatch(r'(LOAD|STORE) R1,\[(\d+)\]', instruction)
        if match:
            opcode, raw = match.groups()
            address = int(raw)
            if not 0 <= address < len(self.ram):
                raise MachineError('data address outside RAM')
            if opcode == 'LOAD':
                self.r1 = self.ram[address]
            else:
                self.ram[address] = self.r1
            self.pc += 1
        elif re.fullmatch(r'ADD R1,\d+', instruction):
            immediate = int(instruction.split(',')[1])
            if not 0 <= immediate <= 255:
                raise MachineError('immediate outside 0..255')
            result = self.r1 + immediate
            if result > 255:
                raise MachineError('8-bit overflow; state unchanged')
            self.r1 = result
            self.pc += 1
        elif instruction == 'HALT':
            self.halted = True
        else:
            raise MachineError('invalid instruction')
        return self.state()

    def run(self, max_steps=100):
        if type(max_steps) is not int or max_steps < 1:
            raise MachineError('max_steps must be positive')
        states = [self.state()]
        for _ in range(max_steps):
            if self.halted:
                return states
            states.append(self.step())
        if not self.halted:
            raise MachineError('step limit reached')
        return states


class DirectMappedCache:
    """Read-access model: two lines, two bytes/block, initially invalid.

    Only tags and modeled access outcomes are recorded, not cached data or timing.
    """
    def __init__(self):
        self.tags = [None, None]
        self.hits = 0
        self.misses = 0

    def access(self, address):
        if type(address) is not int or address < 0:
            raise ValueError('address must be a nonnegative integer')
        block = address // 2
        line = block % 2
        tag = block // 2
        hit = self.tags[line] == tag
        if hit:
            self.hits += 1
        else:
            self.misses += 1
            self.tags[line] = tag
        return block, line, tag, hit


PROGRAM = ('LOAD R1,[0]', 'ADD R1,2', 'STORE R1,[1]', 'HALT')


def main():
    cpu = CPU(PROGRAM, [40, 0, 0, 0])
    print('CPU: unsigned 8-bit R1; overflow=error; separate code/data; HALT keeps PC')
    print('initial: PC=0 R1=0 RAM=[40, 0, 0, 0] halted=False')
    for instruction in PROGRAM:
        before = cpu.pc
        state = cpu.step()
        print(f'{instruction}: PC={before}->{state.pc} R1={state.r1} RAM={list(state.ram)} halted={state.halted}')
    print('CACHE: 2 lines, 2 bytes/block, initially empty; read accesses only')
    cache = DirectMappedCache()
    for address in (0, 1, 0, 4, 0):
        block, line, tag, hit = cache.access(address)
        print(f'address={address} block={block} line={line} tag={tag}: {"HIT" if hit else "MISS"}')
    print(f'hits={cache.hits} misses={cache.misses}; modeled counts, not hardware timing')
    for label, program, ram in (
        ('invalid instruction', ['MULT R1,2'], [40]),
        ('RAM bounds', ['LOAD R1,[4]'], [40, 0, 0, 0]),
        ('overflow', ['LOAD R1,[0]', 'ADD R1,2'], [255]),
    ):
        machine = CPU(program, ram)
        try:
            machine.run()
        except MachineError as error:
            print(f'guard ({label}): {error}')


if __name__ == '__main__':
    main()
