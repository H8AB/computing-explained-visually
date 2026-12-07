"""Scope, a restricted arithmetic interpreter and a separate-chaining toy table."""
offset = 10


def sum_down(n, trail):
    offset = n
    trail.append(offset)
    if n == 0:
        return 0
    return offset + sum_down(n-1, trail)


def checked_sum_down(n):
    if not isinstance(n, int) or isinstance(n, bool) or not 0 <= n <= 50:
        raise ValueError('This bounded demonstration accepts integer n from 0 to 50')
    trail = []
    return sum_down(n, trail), trail


def tokenize(source):
    if len(source) > 256:
        raise ValueError('The demonstration accepts at most 256 source characters')
    result = []
    i = 0
    while i < len(source):
        char = source[i]
        if char.isspace():
            i += 1; continue
        if '0' <= char <= '9':
            end = i+1
            while end < len(source) and '0' <= source[end] <= '9':
                end += 1
            result.append(('INT', int(source[i:end]))); i = end
        elif char in '+*()':
            result.append((char, char)); i += 1
        else:
            raise SyntaxError(f'Unsupported character: {char}')
    return result + [('EOF', None)]


class Parser:
    def __init__(self, tokens):
        self.tokens, self.position = tokens, 0

    def take(self, kind):
        token = self.tokens[self.position]
        if token[0] != kind:
            raise SyntaxError(f'Expected {kind}, found {token[0]}')
        self.position += 1
        return token[1]

    def atom(self):
        if self.tokens[self.position][0] == 'INT':
            return ('Int', self.take('INT'))
        self.take('(')
        value = self.expr()
        self.take(')')
        return value

    def term(self):
        value = self.atom()
        while self.tokens[self.position][0] == '*':
            self.take('*'); value = ('Mul', value, self.atom())
        return value

    def expr(self):
        value = self.term()
        while self.tokens[self.position][0] == '+':
            self.take('+'); value = ('Add', value, self.term())
        return value

    def parse(self):
        tree = self.expr()
        self.take('EOF')
        return tree


def evaluate(tree):
    if tree[0] == 'Int':
        return tree[1]
    left, right = evaluate(tree[1]), evaluate(tree[2])
    if tree[0] == 'Add': return left+right
    if tree[0] == 'Mul': return left*right
    raise ValueError('Unknown tree node')


class ToyHashTable:
    """ASCII sum hash and chaining. This is not Python dict's implementation."""
    def __init__(self, capacity=4):
        self.buckets = [[] for _ in range(capacity)]
        self.size = 0

    @staticmethod
    def full_hash(key):
        if not isinstance(key, str) or not key.isascii():
            raise ValueError('Toy keys must be ASCII strings')
        return sum(ord(char) for char in key)

    def find(self, key):
        chain = self.buckets[self.full_hash(key) % len(self.buckets)]
        compared = []
        for stored_key, value in chain:
            compared.append(stored_key)
            if stored_key == key:
                return True, value, compared
        return False, None, compared

    def put(self, key, value):
        bucket = self.full_hash(key) % len(self.buckets)
        for i, (stored_key, _) in enumerate(self.buckets[bucket]):
            if stored_key == key:
                self.buckets[bucket][i] = (key, value)
                return
        if (self.size+1)/len(self.buckets) > 0.75:
            previous = [pair for chain in self.buckets for pair in chain]
            self.buckets = [[] for _ in range(2*len(self.buckets))]
            for old_key, old_value in previous:
                self.buckets[self.full_hash(old_key) % len(self.buckets)].append((old_key, old_value))
        self.buckets[self.full_hash(key) % len(self.buckets)].append((key, value))
        self.size += 1


def reserve_typed_but_wrong(stock: int, quantity: int) -> int:
    return stock-quantity


def reserve_checked(stock, quantity):
    if any(not isinstance(x, int) or isinstance(x, bool) for x in (stock, quantity)):
        raise ValueError('Stock and quantity must be integers')
    if stock < 0 or quantity <= 0 or quantity > stock:
        raise ValueError('Invalid reservation')
    return stock-quantity


def main():
    answer, trail = checked_sum_down(2)
    print('recursive answer:', answer, 'shared trail:', trail, 'global offset:', offset)
    for source in ['2 + 3 * 4', '(2 + 3) * 4']:
        tokens = tokenize(source); tree = Parser(tokens).parse()
        print('source:', source, 'tokens:', tokens)
        print('AST:', tree, 'result:', evaluate(tree))
    for source in ['2 + * 3', '2 @ 3', '2 3']:
        try:
            Parser(tokenize(source)).parse()
        except SyntaxError:
            print('rejected:', source)
    print('typed but wrong reservation:', reserve_typed_but_wrong(1, 2))
    try:
        reserve_checked(1, 2)
    except ValueError:
        print('checked reservation: rejected')
    table = ToyHashTable()
    for key, value in [('ad',10),('bc',20),('a',30)]: table.put(key, value)
    print('four buckets:', table.buckets)
    print('find bc:', table.find('bc'))
    print('find da:', table.find('da'))
    table.put('b',40)
    print('eight buckets:', table.buckets)


if __name__ == '__main__':
    main()
