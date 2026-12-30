#pathlib.path.exists()

from pathlib import Path

filename = Path(r"E:/Python/Exercise/practice.text")
if filename.exists():
    print("file exists")
else:
    print("file does not exist, creating file.")
    
    fh=open(filename, 'xt') 
    fh.write("path is imported from pathlib")
    fh.close()