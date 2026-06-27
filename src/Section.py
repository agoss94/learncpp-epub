
class Section:

    def __init__(self, number, title, link):
        self.number = number
        self.title = title
        self.link = link

    def get_file_name(self):
        return f"{self.title.replace('.', '_')}"
