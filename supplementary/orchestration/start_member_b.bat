@echo off
rem Member B (M40): opens a new tab in the current Windows Terminal window with three worker panes.
rem chief-b is the session that is already open; do not close it.
setlocal
cd /d "%~dp0..\.."
set "ROOT=%CD%"
set "RUN=%ROOT%\supplementary\orchestration\run_agent.bat"
wt -w 0 new-tab --title "B workers" -d "%ROOT%" cmd /k "%RUN%" b-audit medium ; split-pane -V -d "%ROOT%" cmd /k "%RUN%" b-validator medium ; split-pane -H -d "%ROOT%" cmd /k "%RUN%" b-tests medium
