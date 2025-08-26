import argparse
import re
import sys
from uxy import base

def _linux(args, uxy_args):
    parser = argparse.ArgumentParser("__main__.py ps", add_help=False)
    options = [
        ("-c", "store_true"), ("--context", "store_true"), ("-f", "store_true"),
        ("-F", "store_true"), ("-j", "store_true"), ("-l", "store_true"),
        ("-M", "store_true"), ("-o", 1), ("-O", 1), ("-y", "store_true"),
        ("--cols", 1), ("--columns", 1), ("--forest", "store_true"),
        ("-H", "store_true"), ("--headers", "store_true"), ("--lines", 1),
        ("--no-headers", "store_true"), ("--rows", 1), ("--width", 1),
        ("--help", 1)
    ]
    for opt, nargs in options:
        parser.add_argument(opt, action="store_true" if nargs == "store_true" else None, nargs=nargs if isinstance(nargs, int) else None, default=argparse.SUPPRESS)
    
    base.check_args(args, parser)

    if uxy_args.long:
        fmtargs = ['-FMlww', '--no-headers']
        regexp = re.compile(r'\s*' + r'\s+'.join([r'([^\s]*)'] * 18) + r'\s+(.*)')
        fmt = base.Format("CONTEXT        F  S  UID        PID    PPID    C  PRI  NI  ADDR  SZ        WCHAN    RSS     PSR  STIME   TTY    TIME       CMD")
    else:
        fmtargs = ['-ww', '--no-headers']
        regexp = re.compile(r'\s*' + r'\s+'.join([r'([^\s]*)'] * 4) + r'\s+(.*)')
        fmt = base.Format("PID      TTY      TIME       CMD")

    proc = base.launch(uxy_args, ['ps'] + fmtargs + args[1:])
    base.writeline(fmt.render())
    for ln in proc:
        m = regexp.match(ln)
        if m:
            fields = [base.encode_field(m.group(i)) for i in range(1, regexp.groups + 1)]
            base.writeline(fmt.render(fields))
    return proc.wait()

def _bsd(args, uxy_args):
    fmtargs = []
    regexp = re.compile(r'\s*' + r'\s+'.join([r'([^\s]*)'] * 4) + r'\s+(.*)')
    fmt = base.Format("PID     TTY         TIME       CMD")
    proc = base.launch(uxy_args, ['ps'] + fmtargs + args[1:])
    proc.readline()
    base.writeline(fmt.render())
    for ln in proc:
        m = regexp.match(ln)
        if m:
            fields = [base.encode_field(m.group(i)) for i in range(1, regexp.groups + 1)]
            base.writeline(fmt.render(fields))
    return proc.wait()

def ps(args, uxy_args):
    return _linux(args, uxy_args) if uxy_args.platform.startswith("linux") else _bsd(args, uxy_args)
