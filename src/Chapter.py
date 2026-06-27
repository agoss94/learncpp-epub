class Chapter:

    def __init__(self, index, title):
        self.index = index
        self.title = title
        self.sections = []

    def add_section(self, section):
        self.sections.append(section)
