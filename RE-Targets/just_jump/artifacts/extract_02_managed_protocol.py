#!/usr/bin/env python3
"""Extract evidence-bearing CIL and strings for just_jump's ChallengeAPI."""

from __future__ import annotations

import argparse
import hashlib
from pathlib import Path

import dnfile
from dncil.cil.body.reader import read_method_body_from_bytes
from dncil.clr.token import StringToken, Token


DEFAULT_ASSEMBLY = Path(
    "/home/kaizo/thryvectf/rev/just_jump/Just_Jump/"
    "My project_Data/Managed/Assembly-CSharp.dll.bak"
)


def token_text(pe: dnfile.dnPE, operand: object) -> str:
    if isinstance(operand, StringToken):
        item = pe.net.user_strings.get(operand.rid)
        value = getattr(item, "value", item)
        return f"{operand} {value!r}"
    if not isinstance(operand, Token) or operand.rid == 0:
        return str(operand)

    table_names = {0x04: "Field", 0x06: "MethodDef", 0x0A: "MemberRef"}
    table_name = table_names.get(operand.table)
    if not table_name:
        return str(operand)
    table = getattr(pe.net.mdtables, table_name, None)
    if table is None or operand.rid > len(table.rows):
        return str(operand)
    row = table.rows[operand.rid - 1]
    name = getattr(row, "Name", "")
    return f"{operand} {table_name}:{name}"


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("assembly", nargs="?", type=Path, default=DEFAULT_ASSEMBLY)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()

    raw = args.assembly.read_bytes()
    pe = dnfile.dnPE(data=raw)
    lines = [
        f"assembly={args.assembly}",
        f"sha256={hashlib.sha256(raw).hexdigest()}",
        "",
    ]

    method_names = {
        ".ctor",
        "StartServerSession",
        "CollectCoin",
        "CollectCoinRequest",
        "RequestFlag",
        "FinishRequestCoroutine",
        "<CollectCoinRequest>b__0",
        "<CollectCoinRequest>b__1",
        "<FinishRequestCoroutine>b__0",
        "<FinishRequestCoroutine>b__1",
        "MoveNext",
    }

    for type_row in pe.net.mdtables.TypeDef.rows:
        type_name = str(type_row.TypeName)
        selected_type = "ChallengeAPI" in type_name
        for method_ref in type_row.MethodList:
            method = method_ref.row
            method_name = str(method.Name)
            if not selected_type and method_name not in method_names:
                continue
            if not method.Rva:
                continue
            try:
                body = read_method_body_from_bytes(pe.get_data(method.Rva, 0x4000))
            except Exception as exc:
                lines.append(f"TYPE {type_name} METHOD {method_name} RVA 0x{method.Rva:x}")
                lines.append(f"  PARSE_ERROR {exc}")
                continue

            rendered = []
            relevant = selected_type or method_name != "MoveNext"
            for insn in body.instructions:
                operand = token_text(pe, insn.operand) if insn.operand is not None else ""
                text = f"  IL_{insn.offset:04x}: {insn.mnemonic} {operand}".rstrip()
                rendered.append(text)
                if isinstance(insn.operand, StringToken):
                    string_value = token_text(pe, insn.operand)
                    if any(
                        marker in string_value
                        for marker in ("/api/", "ngrok", "sessionId", "coinId", "POST")
                    ):
                        relevant = True

            if relevant:
                lines.append(f"TYPE {type_name} METHOD {method_name} RVA 0x{method.Rva:x}")
                lines.extend(rendered)
                lines.append("")

    output = "\n".join(lines)
    print(output)
    if args.output:
        args.output.write_text(output + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
