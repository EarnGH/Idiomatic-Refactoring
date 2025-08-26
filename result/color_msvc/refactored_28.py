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
                        self.parse_message(line, self._get_color(line))
                        if any(keyword in line for keyword in [': warning ', ': error ', ': fatal error ', ': note: '])
                        else line
                        for line in rec.msg.splitlines()
                    ]
                    rec.msg = "\n".join(lines)
            frame = frame.f_back
        return super().format(rec)

    def _get_color(self, line):
        if ': warning ' in line:
            return self.colors.YELLOW
        elif ': error ' in line or ': fatal error ' in line:
            return self.colors.RED + (self.colors.BOLD if ': fatal error ' in line else '')
        elif ': note: ' in line:
            return self.colors.CYAN
        return ''

def options(opt):
    Logs.log.handlers[0].setFormatter(ColorMSVCFormatter(Logs.colors))
