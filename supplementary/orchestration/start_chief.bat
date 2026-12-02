@echo off
rem Only if a chief session was lost. Usage: start_chief.bat a   or   start_chief.bat b
rem Prefer resuming the old one first: claude --resume
cd /d "%~dp0..\.."
title chief-%1
call claude -n chief-%1 --model opus --effort high "You are chief-%1 of our pair. Read AGENTS.md, supplementary/orchestration/README.md, supplementary/briefs/_common.md and supplementary/briefs/chief-%1.md, then all handoffs and both mailbox files, and tell the member in Turkish where we stand."
