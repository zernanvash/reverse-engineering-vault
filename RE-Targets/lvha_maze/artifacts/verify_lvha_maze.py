import pefile

pe = pefile.PE('RE-Targets/lvha_maze/extracted/LvHaMaze.exe')
print("Target: LvHaMaze.exe")
print(f"Image Base: {hex(pe.OPTIONAL_HEADER.ImageBase)}")
print(f"Entrypoint RVA: {hex(pe.OPTIONAL_HEADER.AddressOfEntryPoint)}")
print(f"Sections count: {len(pe.sections)}")
for s in pe.sections:
    print(f"Section {s.Name.decode().rstrip('\\x00')}: VirtualAddress={hex(s.VirtualAddress)}, VirtualSize={hex(s.Misc_VirtualSize)}, RawSize={hex(s.SizeOfRawData)}")

print("Verified binary structure successfully.")
