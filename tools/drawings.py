# Writes drawings as JSON that people can see: one row of pixels per line.
import json


def dump(value, depth=0):
    pad, inner = '  ' * depth, '  ' * (depth + 1)
    if isinstance(value, dict) and value:
        items = [f'{json.dumps(k)}: {dump(v, depth + 1)}' for k, v in value.items()]
        if not any(isinstance(v, (dict, list)) for v in value.values()) and len(pad + ', '.join(items)) <= 106:      # a short palette
            return '{ ' + ', '.join(items) + ' }'
        return '{\n' + ',\n'.join(inner + i for i in items) + f'\n{pad}}}'
    if isinstance(value, list):
        return '[\n' + ',\n'.join(inner + dump(v, depth + 1) for v in value) + f'\n{pad}]'
    return json.dumps(value)


def save(path, drawings):
    with open(path, 'w') as file:
        file.write(dump(drawings) + '\n')
