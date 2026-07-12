from filesystem.manager import FileSystemManager

fs = FileSystemManager()

print("=" * 60)
print("QOMA METADATA ENGINE TEST")
print("=" * 60)

fs.create_folder("metadata_demo")

fs.write_file(
    "metadata_demo/info.txt",
    "Hello Metadata Engine"
)

print()

info = fs.metadata_info(
    "metadata_demo/info.txt"
)

for key, value in info.items():

    print(f"{key}: {value}")