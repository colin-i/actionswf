#!/usr/bin/python3

"""
oaalternativer.py

Generic text-manipulation helpers for editing JS-like function bodies embedded
in a larger text blob. Built to do the following, for any function found by name:

	1. Locate the function's `while( ... ) { ... }` block.
	2. Inside that block, replace first `break[ loop];` with whatever code follows the
		while-block (i.e. "what is outside the while code block").
	3. Inside that block, find the first `if(!...) { ... }` block and:
		- replace its body with `continue;`
		- move the original body to right after the if-block's closing brace
		 (so `if(!x){ return false; }` becomes `if(x){ continue; } return false;`)

Works via brace/paren matching rather than fixed-format regex, so it isn't
tied to the exact spacing/indentation of the example.
"""

import os
import re
import sys


def find_matching_brace(text, open_index):
	"""Given the index of a '{' return the index of its matching '}'."""
	depth = 0
	for i in range(open_index, len(text)):
		if text[i] == '{':
			depth += 1
		elif text[i] == '}':
			depth -= 1
			if depth == 0:
				return i
	raise ValueError("No matching '}' found")

def find_matching_paren(text, open_index):
	"""Given the index of a '(' return the index of its matching ')'."""
	depth = 0
	for i in range(open_index, len(text)):
		if text[i] == '(':
			depth += 1
		elif text[i] == ')':
			depth -= 1
			if depth == 0:
				return i
	raise ValueError("No matching ')' found")

def extract_function(text, func_name):
	"""Return (start, end) span of `function func_name(...) { ... }` including braces."""
	pattern = re.compile(r'function\s+' + re.escape(func_name) + r'\s*\([^)]*\)\s*\{')
	m = pattern.search(text)
	if not m:
		raise ValueError(f"Function '{func_name}' not found")
	brace_open = m.end() - 1
	brace_close = find_matching_brace(text, brace_open)
	return m.start(), brace_close + 1

def extract_while_block(func_text):
	"""Locate the first while(...) { ... } inside func_text."""
	m = re.search(r'while\s*\(', func_text)
	if not m:
		raise ValueError("No while(...) block found")
	paren_open = m.end() - 1
	paren_close = find_matching_paren(func_text, paren_open)
	brace_open = func_text.index('{', paren_close)
	brace_close = find_matching_brace(func_text, brace_open)
	return {
		'while_start': m.start(),
		'brace_open': brace_open,
		'brace_close': brace_close,
	}

BREAK_RE = re.compile(r'\bbreak(?:\s+([A-Za-z_$][\w$]*))?\s*;')

def replace_break_with_after_text(func_text, while_info):
	"""Replace first 'break;' or 'break <label>;' inside the while block with
	the code that follows the while block, and MOVE that code (remove it from
	its original spot). If the break was labeled, also remove the '<label>:'
	that precedes the while."""
	while_start = while_info['while_start']
	block_start = while_info['brace_open']
	block_end = while_info['brace_close']
	inner = func_text[block_start + 1:block_end]

	tail_start = block_end + 1
	tail = func_text[tail_start:]
	last_brace_idx = tail.rindex('}')  # function's own closing brace
	after_while = tail[:last_brace_idx].strip()

	# 1) copy the "outside" text into the first break (labeled or not)
	m = BREAK_RE.search(inner)
	if not m:
		raise ValueError("No break; or break <label>; statement found")
	label = m.group(1)
	inner_new = inner[:m.start()] + after_while + inner[m.end():]

	# 2) if labeled, drop the 'label:' sitting right above the while
	before_while = func_text[:while_start]
	if label:
		before_while, n = re.subn(
			r'\b' + re.escape(label) + r'\s*:\s*$', '', before_while
		)
		if n == 0:
			raise ValueError(f"Label '{label}:' not found right above the while")

	# 3) move it: remove the original text from after the while block,
	#    keeping just the function's closing brace on its own line
	new_tail = '\n' + tail[last_brace_idx:]

	return (
		before_while
		+ func_text[while_start:block_start + 1]
		+ inner_new
		+ func_text[block_end:tail_start]
		+ new_tail
	)

def find_if_not_block(text):
	"""Find the first `if(!...) { ... }` block. Returns the exclamation
	mark's index too, so it can be stripped."""
	m = re.search(r'if\s*\(\s*!', text)
	if not m:
		raise ValueError("No if(!...) block found")
	exclaim_index = text.index('!', m.start())
	paren_open = text.index('(', m.start())
	paren_close = find_matching_paren(text, paren_open)
	brace_open = text.index('{', paren_close)
	brace_close = find_matching_brace(text, brace_open)
	return {
		'exclaim_index': exclaim_index,
		'brace_open': brace_open,
		'brace_close': brace_close,
	}

def convert_if_block_to_continue(text, indent='      '):
	"""
	Turn:
		if(!x) { <body> }
	into:
		if(x) { continue; } <body>
	(drops the '!' and moves <body> to right after the block)
	"""
	info = find_if_not_block(text)
	exclaim_index = info['exclaim_index']
	brace_open = info['brace_open']
	brace_close = info['brace_close']
	body = text[brace_open + 1:brace_close].strip()

	new_text = (
		text[:exclaim_index]                          # up to (not including) '!'
		+ text[exclaim_index + 1:brace_open + 1]       # rest of condition + '{'
		+ f'\n{indent}   continue;\n{indent}'
		+ text[brace_close:brace_close + 1]            # the '}'
		+ f'\n{indent}' + body
		+ text[brace_close + 1:]
	)
	return new_text

def transform_function(source, func_name, do_break=True, do_not=True):
	"""Apply the requested transformation(s) to `func_name` inside `source`
	text and return the new full source text.

	do_break -- apply the 'b' transform: break[ loop]; -> moved outside-the-while code
	do_not   -- apply the '!' transform: if(!x){body} -> if(x){continue;} body
	"""
	start, end = extract_function(source, func_name)
	func_text = source[start:end]

	if do_break:
		while_info = extract_while_block(func_text)
		func_text = replace_break_with_after_text(func_text, while_info)

	if do_not:
		while_info = extract_while_block(func_text)  # re-locate (text may have changed)
		while_block_text = func_text[while_info['brace_open']:while_info['brace_close'] + 1]
		new_while_block_text = convert_if_block_to_continue(while_block_text)
		func_text = (
			func_text[:while_info['brace_open']]
			+ new_while_block_text
			+ func_text[while_info['brace_close'] + 1:]
		)

	return source[:start] + func_text + source[end:]

def skip_string_or_comment(text, index, end):
	char = text[index]
	if char in ("'", '"', '`'):
		index += 1
		while index < end:
			if text[index] == '\\':
				index += 2
			elif text[index] == char:
				return index + 1
			else:
				index += 1
		return end
	if char == '/' and index + 1 < end:
		if text[index + 1] == '/':
			newline = text.find('\n', index + 2, end)
			return end if newline == -1 else newline
		if text[index + 1] == '*':
			close = text.find('*/', index + 2, end)
			return end if close == -1 else close + 2
	return None

def find_matching_code_delimiter(text, open_index):
	pairs = {'(': ')', '[': ']', '{': '}'}
	closing = {value: key for key, value in pairs.items()}
	stack = [text[open_index]]
	index = open_index + 1
	while index < len(text):
		skipped = skip_string_or_comment(text, index, len(text))
		if skipped is not None:
			index = skipped
			continue
		char = text[index]
		if char in pairs:
			stack.append(char)
		elif char in closing:
			if not stack or stack[-1] != closing[char]:
				raise ValueError(f"Unexpected {char!r} while matching delimiter")
			stack.pop()
			if not stack:
				return index
		index += 1
	raise ValueError("No matching delimiter found")

def code_identifiers(text, start=0, end=None):
	if end is None:
		end = len(text)
	index = start
	while index < end:
		skipped = skip_string_or_comment(text, index, end)
		if skipped is not None:
			index = skipped
			continue
		char = text[index]
		if char.isalpha() or char in '_$':
			word_start = index
			index += 1
			while index < end and (text[index].isalnum() or text[index] in '_$'):
				index += 1
			yield text[word_start:index], word_start, index
		else:
			index += 1

def skip_code_whitespace(text, index, end):
	while index < end:
		if text[index].isspace():
			index += 1
			continue
		skipped = skip_string_or_comment(text, index, end)
		if skipped is None:
			break
		index = skipped
	return index

def split_for_header(header):
	parts = []
	part_start = 0
	stack = []
	pairs = {'(': ')', '[': ']', '{': '}'}
	closing = {value: key for key, value in pairs.items()}
	index = 0
	while index < len(header):
		skipped = skip_string_or_comment(header, index, len(header))
		if skipped is not None:
			index = skipped
			continue
		char = header[index]
		if char in pairs:
			stack.append(char)
		elif char in closing and stack and stack[-1] == closing[char]:
			stack.pop()
		elif char == ';' and not stack:
			parts.append(header[part_start:index])
			part_start = index + 1
		index += 1
	parts.append(header[part_start:])
	return parts

def loop_body_range(text, keyword, start, end):
	index = skip_code_whitespace(text, start + len(keyword), end)
	if keyword != 'do':
		if index >= end or text[index] != '(':
			return None
		index = find_matching_code_delimiter(text, index) + 1
		index = skip_code_whitespace(text, index, end)
	if index >= end or text[index] != '{':
		return None
	close = find_matching_code_delimiter(text, index)
	return index, close + 1

def loop_has_continue(text, body_start, body_end):
	tokens = list(code_identifiers(text, body_start + 1, body_end))
	nested_bodies = []
	for word, start, _ in tokens:
		if word in ('for', 'while', 'do'):
			body = loop_body_range(text, word, start, body_end)
			if body is not None:
				nested_bodies.append(body)
	for word, start, _ in tokens:
		if word == 'continue' and not any(
			nested_start <= start < nested_end for nested_start, nested_end in nested_bodies
		):
			return True
	return False

def convert_for_without_continue(source):
	converted = 0
	while True:
		candidate = None
		for word, start, end in code_identifiers(source):
			if word != 'for':
				continue
			open_paren = skip_code_whitespace(source, end, len(source))
			if open_paren >= len(source) or source[open_paren] != '(':
				continue
			close_paren = find_matching_code_delimiter(source, open_paren)
			parts = split_for_header(source[open_paren + 1:close_paren])
			if len(parts) != 3:
				continue
			open_brace = skip_code_whitespace(source, close_paren + 1, len(source))
			if open_brace >= len(source) or source[open_brace] != '{':
				continue
			close_brace = find_matching_code_delimiter(source, open_brace)
			if loop_has_continue(source, open_brace, close_brace + 1):
				continue
			candidate = (start, close_paren, open_brace, close_brace, parts)
			break
		if candidate is None:
			break

		start, close_paren, open_brace, close_brace, parts = candidate
		init, condition, increment = (part.strip() for part in parts)
		line_start = source.rfind('\n', 0, start) + 1
		line_indent = source[line_start:start]
		indent = line_indent if not line_indent.strip() else ''
		body = source[open_brace + 1:close_brace]
		if increment:
			body_content = body.rstrip()
			body_indent = next(
				(line[:len(line) - len(line.lstrip(' \t'))]
				 for line in body.splitlines() if line.strip()),
				indent + '\t'
			)
			body = body_content + '\n' + body_indent + increment + ';\n' + indent

		replacement = ''
		if init:
			replacement = init + ';\n' + indent
		replacement += 'while (' + (condition or 'true') + ')'
		replacement += source[close_paren + 1:open_brace + 1]
		replacement += body + '}'
		source = source[:start] + replacement + source[close_brace + 1:]
		converted += 1
	return source, converted

def resolve_control_file(target_path, dbg_marker='.dbg'):
	"""
	Given the target source-file path like '../a.dbg/0_1' or '../a.dbg/4'
	(this is the file that CONTAINS the JS-like text/functions to edit),
	find the '.dbg' marker in the path and split it into:
		base   = '../a'          (everything before '.dbg')
		suffix = '0_1'  or '4'   (everything after '.dbg/')
	and return (base, suffix, control_file) where
	control_file = f'{base}.{suffix}' (e.g. '../a.0_1' or '../a.4') --
	this is the file holding the transform instructions, e.g. 'easy_stop b !'.
	"""
	idx = target_path.find(dbg_marker)
	if idx == -1:
		raise ValueError(f"'{dbg_marker}' not found in path: {target_path}")

	base = target_path[:idx]
	remainder = target_path[idx + len(dbg_marker):]
	suffix = remainder.lstrip('/\\')
	if not suffix:
		raise ValueError(f"No suffix found after '{dbg_marker}/' in: {target_path}")

	control_file = f"{base}.{suffix}"
	return base, suffix, control_file

def parse_control_line(line):
	"""
	Parse a control-file line like:
		easy_stop b !
		easy_stop b
		easy_stop !
	Returns (func_name, do_break, do_not).
	"""
	tokens = line.split()
	func_name = tokens[0]
	flags = set(tokens[1:])
	do_break = 'b' in flags
	do_not = '!' in flags
	return func_name, do_break, do_not

def run(target_path):
	"""Full CLI flow: target_path (sys.argv[1], e.g. '../a.dbg/0_1') is the
	file holding the JS-like text/functions to transform. Its '.dbg' marker
	is used to derive the control file (e.g. '../a.0_1') which holds lines
	like 'easy_stop b !' describing what to do to which function. Applies
	the requested transform(s) to each named function and writes the result
	back to target_path in place."""
	base, suffix, control_file = resolve_control_file(target_path)

	global verbose
	verbose=os.environ.get("verbose")

	if not os.path.isfile(target_path):
		raise FileNotFoundError(f"Target file not found: {target_path}")

	with open(target_path, encoding="utf-8") as f:
		source = f.read()

	# ffdec wraps identifiers that are reserved words (or otherwise invalid)
	# in section signs, e.g. §new§; the SWF stores the bare identifier.
	source = re.sub(r'(?<!§)§([^§]+)§(?!§)', r'\1', source)

	if os.path.isfile(control_file):
		with open(control_file) as f:
			control_lines = [ln.strip() for ln in f if ln.strip()]

		for line in control_lines:
			func_name, do_break, do_not = parse_control_line(line)
			if not do_break and not do_not:
				error(f"Error: no 'b' or '!' flag on line '{line}'")
			try:
				source = transform_function(source, func_name, do_break=do_break, do_not=do_not)
				info(f"Transformed '{func_name}' (b={do_break}, !={do_not})")
			except ValueError as e:
				error(f"Error: '{func_name}': {e}")

	source, converted = convert_for_without_continue(source)
	if converted:
		info(f"Converted {converted} for-loop(s) without continue to while")

	with open(target_path, 'w', encoding="utf-8") as f:
		f.write(source)

	info(f"Updated: {target_path}")

def info(a):
	if verbose:
		print(a)
def error(a):
	print(a)
	sys.exit(1)

if __name__ == '__main__':
	if len(sys.argv) < 2:
		error("no input file")

	run(sys.argv[1])
