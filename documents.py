import os
from pathlib import Path
from variables import HR_FOLDER


class DocumentFinder:

    def find_gov_id(self, first_name, last_name):

        base_folder = Path(
            r"C:\Users\a.stirban\OneDrive - Glent Group\HR - Finland - BC"
        )

        search_text = f"{last_name}, {first_name}".lower()

        valid_extensions = (
            ".pdf",
            ".jpg",
            ".jpeg",
            ".png"
        )

        for root, dirs, files in os.walk(base_folder):

            folder_name = Path(root).name.lower()

            if search_text not in folder_name:
                continue

            # priority 1 - PASSPORT

            for file in files:

                file_lower = file.lower()

                if (
                    "passport" in file_lower
                    and file_lower.endswith(valid_extensions)
                ):
                    return [
                        str(Path(root) / file)
                    ]

            # priority 2 - ID AND POA

            for file in files:

                file_lower = file.lower()

                if (
                    ("id and poa" in file_lower
                     or "id & poa" in file_lower)
                    and file_lower.endswith(valid_extensions)
                ):
                    return [
                        str(Path(root) / file)
                    ]

            # priority 3 - ID FRONT + ID BACK

            id_files = []

            for file in files:

                file_lower = file.lower()

                if (
                    ("id front" in file_lower
                     or "id back" in file_lower)
                    and file_lower.endswith(valid_extensions)
                ):
                    id_files.append(
                        str(Path(root) / file)
                    )

            if len(id_files) > 0:
                return id_files

            # priority 4 - ID 

            for file in files:

                file_lower = file.lower()

                if (
                    "id" in file_lower
                    and "tax" not in file_lower
                    and file_lower.endswith(valid_extensions)
                ):
                    return [
                        str(Path(root) / file)
                    ]

        print(
            f"No GOV ID found for "
            f"{first_name} {last_name}"
        )

        return None


