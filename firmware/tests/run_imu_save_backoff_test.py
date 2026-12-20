"""Host build of tests/imu_save_backoff_test.cpp against src/sensors/BNO085Sensor.cpp with tests/imu_mocks."""
from pathlib import Path
import os, subprocess
r = Path(__file__).resolve().parents[1]; out = r / 'build-output/imu-host'; out.mkdir(parents=True, exist_ok=True)
cc = Path(os.path.expanduser('~/.platformio/packages/toolchain-gccmingw32/bin/g++.exe'))
env = os.environ.copy(); env['PATH'] = str(cc.parent) + os.pathsep + env['PATH']
lib = r / '.pio/libdeps/gladiator_s3/Adafruit BNO08x/src'; exe = out / 'imu-save-backoff.exe'
subprocess.run([str(cc), '-std=c++17', '-I', str(r / 'tests/imu_mocks'), '-I', str(r / 'src/sensors'), '-I', str(r / 'src'), '-I', str(lib),
                str(r / 'tests/imu_save_backoff_test.cpp'), str(r / 'src/sensors/BNO085Sensor.cpp'), '-o', str(exe)], check=True, env=env)
subprocess.run([str(exe)], check=True, env=env, timeout=10)
