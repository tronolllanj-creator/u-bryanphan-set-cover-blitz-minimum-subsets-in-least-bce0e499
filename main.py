# make.fun u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499
import os
sys = __import__("sys")


def cover_size(u, subsets):
    full = (1 << u) - 1
    total_mask = 0
    for m in subsets:
        total_mask |= m
    if total_mask != full:
        return -1

    # Clean subsets: drop empty, drop duplicates, sort by bit count descending
    cleaned = set()
    for m in subsets:
        if m != 0:
            cleaned.add(m)
    
    # Maximal subset filtering
    sorted_subsets = sorted(list(cleaned), key=lambda x: x.bit_count(), reverse=True)
    kept = []
    for m in sorted_subsets:
        if any((m | k) == k for k in kept):
            continue
        kept.append(m)
    subsets = kept

    if subsets and subsets[0] == full:
        return 1

    cover = [[] for _ in range(u)]
    for idx, m in enumerate(subsets):
        temp_m = m
        while temp_m:
            b = temp_m & -temp_m
            e = b.bit_length() - 1
            cover[e].append(idx)
            temp_m ^= b

    pref = [0]
    for m in subsets:
        pref.append(pref[-1] + m.bit_count())

    conflict = [0] * u
    for e in range(u):
        c_mask = 0
        for idx in cover[e]:
            c_mask |= subsets[idx]
        conflict[e] = c_mask

    pack_order = list(range(u))
    pack_order.sort(key=lambda e: conflict[e].bit_count())

    subsets_tuple = tuple(subsets)
    cover_tuple = tuple(tuple(lst) for lst in cover)
    pack_data = tuple(((1 << e), conflict[e]) for e in pack_order)
    clen = tuple(len(lst) for lst in cover)

    # Greedy upper bound
    unc = full
    ub = 0
    while unc:
        best_mask = 0
        best_overlap = -1
        for m in subsets_tuple:
            overlap = (m & unc).bit_count()
            if overlap > best_overlap:
                best_overlap = overlap
                best_mask = m
        unc ^= (best_mask & unc)
        ub += 1

    # Lower bound 1: size where pref >= u
    lb1 = 0
    for r in range(len(pref)):
        if pref[r] >= u:
            lb1 = r
            break

    # Lower bound 2: independent conflict packing
    lb2 = 0
    w_unc = full
    for mask_e, c_mask in pack_data:
        if w_unc & mask_e:
            lb2 += 1
            w_unc &= ~c_mask
            if not w_unc:
                break

    lb = max(lb1, lb2)
    if lb >= ub:
        return ub

    fail = {}

    def dfs(unc, rem):
        if not unc:
            return True
        if rem == 0:
            return False
        uc = unc.bit_count()
        if uc > pref[rem]:
            return False
        if unc in fail and fail[unc] >= rem:
            return False

        # Packing bound inside dfs
        w_unc = unc
        cnt = 0
        for mask_e, c_mask in pack_data:
            if w_unc & mask_e:
                cnt += 1
                if cnt > rem:
                    fail[unc] = rem
                    return False
                w_unc &= ~c_mask
                if not w_unc:
                    break

        need = uc - pref[rem - 1]

        # Choose branching element
        best_e = -1
        min_len = 1000000
        temp_unc = unc
        while temp_unc:
            b = temp_unc & -temp_unc
            e = b.bit_length() - 1
            temp_unc ^= b
            l = clen[e]
            if l < min_len:
                min_len = l
                best_e = e
                if l <= 2:
                    break

        if best_e == -1:
            fail[unc] = rem
            return False

        cand = []
        for idx in cover_tuple[best_e]:
            gain_mask = subsets_tuple[idx] & unc
            gain = gain_mask.bit_count()
            if gain >= need:
                cand.append((gain, idx, gain_mask))

        if not cand:
            fail[unc] = rem
            return False

        cand.sort(reverse=True)

        tried = []
        for gain, idx, gain_mask in cand:
            if any((gain_mask | t) == t for t in tried):
                continue
            tried.append(gain_mask)
            if dfs(unc & ~gain_mask, rem - 1):
                return True

        if unc not in fail or fail[unc] < rem:
            fail[unc] = rem
        return False

    for K in range(lb, ub):
        if dfs(full, K):
            return K

    return ub


def solve(data):
    if not data or not data.strip():
        return ""
    tokens = list(map(int, data.split()))
    if not tokens:
        return ""
    
    T = tokens[0]
    idx = 1
    answers = []
    
    for _ in range(T):
        if idx >= len(tokens):
            break
        u = tokens[idx]
        m = tokens[idx+1]
        idx += 2
        
        subsets = []
        for _ in range(m):
            k = tokens[idx]
            idx += 1
            mask = 0
            for _ in range(k):
                e = tokens[idx]
                idx += 1
                mask |= (1 << e)
            subsets.append(mask)
            
        ans = cover_size(u, subsets)
        answers.append(str(ans))
        
    return "\n".join(answers) + ("\n" if answers else "")


def main():
    input_dir = os.environ.get('MAKEFUN_INPUT_DIR', '/input')
    output_dir = os.environ.get('MAKEFUN_OUTPUT_DIR', '/output')
    
    if os.path.isdir(input_dir):
        files = os.listdir(input_dir)
        in_files = [f for f in files if f.endswith('.in')]
        if in_files:
            in_file = in_files[0]
            base_name = in_file[:-3]
            in_path = os.path.join(input_dir, in_file)
            out_path = os.path.join(output_dir, base_name + '.out')
            os.makedirs(output_dir, exist_ok=True)
            with open(in_path, 'rb') as f:
                data = f.read()
            out_data = solve(data)
            with open(out_path, 'w') as f:
                f.write(out_data)
            return

    data = sys.stdin.buffer.read()
    sys.stdout.write(solve(data))


if __name__ == '__main__':
    main()
