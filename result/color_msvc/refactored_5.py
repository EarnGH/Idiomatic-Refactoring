#!/usr/bin/env python
# encoding: utf-8

# Replaces the default formatter by one which understands MSVC output and colorizes it.
# Modified from color_gcc.py

__author__ = __maintainer__ = "Alibek Omarov <a1ba.omarov@gmail.com>"
__copyright__ = "Alibek Omarov, 2019"

import sys
from waflib import Logs

class ColorMSVCFormatter(Logs.formatter):
    def __init__(self, colors):
        super().__init__()
        self.colors = colors
    
    def parse_message(self, line, color):
        # Split message from 'disk:filepath: type: message'
        parts = line.split(':', 3)
        if len(parts) < 4:
            return line
        
        colored = f"{self.colors.BOLD}{parts[0]}:{parts[1]}:{self.colors.NORMAL}"
        colored += f"{color}{parts[2]}:{self.colors.NORMAL}{parts[3]}"
        return colored
    
    def format(self, rec):
        frame = sys._getframe()
        while frame:
            if frame.f_code.co_name == 'exec_command':
                cmd = frame.f_locals.get('cmd')
                if isinstance(cmd, list) and 'cl.exe' in cmd[0].lower():
                    # Fix file case, it may be CL.EXE or cl.exe
                    lines = [
                        self.parse_message(line, self.colors.YELLOW) if ': warning ' in line else
                        self.parse_message(line, self.colors.RED) if ': error ' in line else
                        self.parse_message(line, self.colors.RED + self.colors.BOLD) if ': fatal error ' in line else
                        self.parse_message(line, self.colors.CYAN) if ': note: ' in line else
                        line
                        for line in rec.msg.splitlines()
                    ]
                    rec.msg = "\n".join(lines)
            frame = frame.f_back
        return super().format(rec)

def options(opt):
    Logs.log.handlers[0].setFormatter(ColorMSVCFormatter(Logs.colors))
