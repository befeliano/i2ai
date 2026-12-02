@echo off
rem Starts one named Claude Code worker. Usage: run_agent.bat <role> <effort>
rem Example: run_agent.bat b-validator medium
cd /d "%~dp0..\.."
title %1
call claude -n %1 --model opus --effort %2 "You are the %1 agent of our pair. Read supplementary/briefs/_common.md and supplementary/briefs/%1.md now, then follow them. Speak Turkish with the member; write files in English."
