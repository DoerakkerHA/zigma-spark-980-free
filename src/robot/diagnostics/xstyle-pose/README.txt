X-Style issue 16 — position/orientation diagnostic (experimental)

Purpose
Collect native candidate coordinates during real navigation. This is NOT a fix
and does not enable a robot marker. The angle and coordinate-frame relationship
are still under investigation. Only navigation SHA256
  dc9fb51d8858cdd83856faf0ab889edb588c0ded3a39f6b70b27aafbe4fcfade
is supported. The script refuses any other binary.

Requirements
Existing SSH access to your X-Style, with permission to read its process memory.
Use your own robot address and existing SSH key. No firmware installation or
reboot is required. Do not run this on another model or modify the hash check.

1. Unzip the package on your computer. Copy its entire directory to
   /tmp/xstyle-issue16-pose-kit on the robot, using your existing SSH/SCP setup.
   Keep pose-probe-arm, capture.sh, SHA256SUMS, README.txt, decode.py and
   pose-probe.c together.
2. Open an SSH terminal to the robot, then run:
     cd /tmp/xstyle-issue16-pose-kit
     chmod 700 pose-probe-arm
     sh capture.sh 120
3. Keep the SSH terminal open. Allow about 10 seconds stationary, then start a
   normal cleaning using your usual controls. Let it travel straight and make
   several normal turns. If practical, pause with your usual controls near the
   end and leave it stationary for the final 10 seconds. Do not reboot or
   restart navigation during the capture. The script does not move or stop it.
4. Wait for "Capture exit code" and "Send this file". Copy that exact .tar.gz
   path from the robot to your computer using your existing SCP/SFTP setup.
   Send the archive and the terminal output through the issue/support channel.
   If the exit code is nonzero, send the archive/output too; do not retry by
   removing checks. Ctrl-C interrupts collection but may leave only the raw
   output directory, without an archive.
5. Also report roughly when you pressed start/pause, whether it actually moved,
   and whether it made left/right turns. A short video showing the robot's
   direction of travel and turns is helpful if convenient. Say whether the map
   was already loaded or created during this run. Do not send your SSH key,
   passwords, or access token.

What is captured
About 600 small samples: monotonic timestamps, map dimensions/origin/resolution,
raw candidate poses, relocation flags, trajectory counts and its last 8 points.
No full memory dump, credentials, movement commands, IPC queue reads, software
replacement, process suspension, restart, or QEMU use. Files are created only
under /tmp. Coordinates reveal a small part of the cleaning route; send the
archive privately if you prefer. Download it before any reboot clears /tmp.

Optional offline decoding (computer, Python 3)
  python3 decode.py /path/to/samples.jsonl > candidates.csv
Column names intentionally say "candidate": these are raw native values, not
validated map pixels or a validated heading. Reject samples with read_ok=false
or stable=false; tail_ok refers only to the bounded trajectory snapshot.
A stable sample does NOT prove that navigation is fresh or localized. Original
JSONL retains hexadecimal values and trajectory tail for further investigation.

Validation performed before distribution
Static ARM build with warnings treated as errors; host tests of bounded vector
reads, /proc process identity parser, decoder offsets and nonfinite values;
shell syntax check. This version has NOT been run on the customer's robot.
The earlier read-only Ciccia probe saw only zero pose/empty trajectory; Ciccia
cannot validate navigation with this firmware/MCU combination.
