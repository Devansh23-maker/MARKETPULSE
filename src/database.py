from pathlib import Path
import subprocess, secrets
import os
os.environ["PATH"] = r"C:\Program Files\PostgreSQL\18\bin;" + os.environ["PATH"]
os.environ["PSYCOPG_IMPL"] = "python"
import psycopg

ROOT = Path('artifacts').resolve()
BIN = Path('C:/Program Files/PostgreSQL/18/bin')
DATA = ROOT / 'pg18'
SECRET = ROOT / '.pgkey'

def connect():
    if not DATA.exists():
        if not SECRET.exists():
            SECRET.write_text(secrets.token_hex(32))
        subprocess.run([BIN/'initdb.exe','-D',DATA,'-U','marketpulse','-A','scram-sha-256',
                        '--pwfile',SECRET,'-E','UTF8','--locale=C'],check=True)
    base = [BIN/'pg_ctl.exe','-D',DATA]
    if subprocess.run(base+['status'],capture_output=True).returncode:
        subprocess.run(base+['-l',ROOT/'server.log','-o','-p 55487 -h 127.0.0.1','start'],check=True)
    return psycopg.connect(host='127.0.0.1',port=55487,dbname='postgres',user='marketpulse',
                            password=SECRET.read_text().strip(),connect_timeout=5)

if __name__=='__main__':
    with connect() as db:
        print(db.execute('select current_user,current_database(),version()').fetchone())
