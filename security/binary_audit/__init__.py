def main() -> None:
    import argparse

    parser = argparse.ArgumentParser(description="Audit a Linux x86_64 ELF binary for OPA")
    parser.add_argument("--binary", required=True, help="Path to target ELF binary")
    parser.add_argument("--out", required=True, help="Output JSON path for OPA input")
    args = parser.parse_args()

    report = inspect_elf_binary(args.binary)
    out_file = write_opa_input_json(report, args.out)
    print(f"Wrote OPA binary audit report to {out_file}")


if __name__ == "__main__":
    main()