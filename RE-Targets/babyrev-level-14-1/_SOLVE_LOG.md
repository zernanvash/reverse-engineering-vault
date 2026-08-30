# SOLVE LOG — babyrev-level-14-1

**Binary**: `/home/kaizo/challenges/pwncollege/babyrev-level-14-1`
**SHA256**: `7803cbcf0611ffaead6444644f3309964fc4540c087750db540b49f576960114`
**Status**: SOLVED
**Flag**: `pwn.college{E3mcOPid4zABXY9cnDrLdC6AoA4.QX2UzMzwCN0MzN3EzW}`
**Last Updated**: 2026-08-08

---

## Approach Queue

| # | Slug | Status | File |
|---|---|---|---|
| 01 | direct_expected_bytes | SOLVED | `approaches/approach_01_direct_expected_bytes.md` |

---

## Handoff Notes

> Written at the end of each BUILD session. Read this before starting the next one.

- No prior BUILD attempts or failed approaches exist.
- GhidraMCP is active at `127.0.0.1:8089`; open program is `babyrev-level-14-1`.
- `FUN_00101a97` sets emulated register `4` to `0x62`, register `1` to `4`, register `2` to `0`, and invokes syscall mask `0x10`; `FUN_00101896` resolves this to `read(0, state+0x62, 4)`.
- It then sets register `4` to `0x82` and register `1` to `1`. For constants `dc`, `d2`, `ec`, `89`, it sets register `2`, stores register `2` at memory[register `4`], and increments register `4` by register `1`.
- The final check is `memcmp(state+0x82, state+0x62, 4)`. Therefore the candidate raw stdin is exactly `dc d2 ec 89`.
- Success opens `/flag`, reads up to 100 bytes, and writes them to stdout. A local run without the intended `/flag` environment may reach success but cannot provide the actual flag.
- Independent local verification reached `CORRECT!`; the same raw input was then sent over the configured SSH account to `/challenge/babyrev-level-14-1` on `dojo.pwn.college`.
- Remote verification returned `pwn.college{E3mcOPid4zABXY9cnDrLdC6AoA4.QX2UzMzwCN0MzN3EzW}`.

---

## Evidence Summary

- 2026-08-08: Target is stripped x86-64 PIE ELF; Full RELRO, canary, NX, SHSTK, and IBT are enabled.
- 2026-08-08: SHA256 is `7803cbcf0611ffaead6444644f3309964fc4540c087750db540b49f576960114`.
- 2026-08-08: GhidraMCP establishes a four-byte equality check between stdin at emulated memory `0x62` and constant bytes `dc d2 ec 89` at `0x82`.
- 2026-08-08: Success path prints `CORRECT! Your flag: ` and streams `/flag` to stdout.
- 2026-08-08: Remote execution of the original challenge path with stdin `dc d2 ec 89` returned the verified pwn.college flag.
