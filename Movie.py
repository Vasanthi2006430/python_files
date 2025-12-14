class Movie:
    def __init__(self,title,director,year,genre):
        self.title=title
        self.director=director
        self.year=year
        self.genre=genre
    def display(self):
        print("title: ",self.title)
        print("director: ",self.director)
        print("year: ",self.year)
        print("genre: ",self.genre)
obj=Movie("RRR","rajamouli",2024,"action")
obj.display()
