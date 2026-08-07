set pagination off
set confirm off
set debuginfod enabled off
break *0x52c580
run
python
import gdb, struct

inf = gdb.selected_inferior()

def u64(addr):
    return struct.unpack('<Q', bytes(inf.read_memory(addr, 8)))[0]

def dump_map(global_addr, direction):
    m = u64(global_addr)
    used = u64(m)
    directory = u64(m + 16)
    table = u64(directory)
    groups = u64(table + 16)
    mask = u64(table + 24)
    print('DEBUG %s m=%#x used=%d dir=%#x table=%#x groups=%#x mask=%#x' %
          (direction, m, used, directory, table, groups, mask))
    if mask > 0x1000:
        raise RuntimeError('implausible Swiss table mask')
    found = []
    # Go 1.24 Swiss map: group = ctrl uint64 + 8 slots.
    # Value is []byte, so slot = key uint64 + slice(ptr,len,cap), 32 bytes.
    for gi in range(mask + 1):
        base = groups + gi * 0x108
        ctrl = u64(base)
        for si in range(8):
            c = (ctrl >> (si * 8)) & 0xff
            if c & 0x80:  # empty/deleted control byte
                continue
            slot = base + 8 + si * 32
            key = u64(slot)
            ptr = u64(slot + 8)
            length = u64(slot + 16)
            if length > 0x1000:
                print('BAD_SLOT %s group=%d slot=%d ctrl=%#x key=%#x ptr=%#x len=%#x' %
                      (direction, gi, si, ctrl, key, ptr, length))
                continue
            value = bytes(inf.read_memory(ptr, length)).hex()
            found.append((key, value))
    print('MAP %s used=%d recovered=%d groups=%d' %
          (direction, used, len(found), mask + 1))
    for key, value in sorted(found):
        print('%d%s %s' % (key, direction, value))

dump_map(0x744080, 'A')
dump_map(0x744088, 'D')
end
quit
