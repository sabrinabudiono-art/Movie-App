import statistics
import random
import matplotlib.pyplot as plt
from thefuzz import process
import movie_storage_sql as storage
import requests
import os
from dotenv import load_dotenv

load_dotenv()
API_KEY = os.getenv('API_KEY')


def print_list_of_movies():
    """
    prints all the movies in the database
    """
    movies = storage.list_movies()
    print(f"{len(movies)} movies in total")
    for movie, data in movies.items():
        print(f"{movie} ({data['year']}): {data['rating']}")


def movie_name_not_empty():
    """
    make sure the inputted movie name is not empty
    """
    while True:
        new_movie_name = input("Enter new movie name: ")
        if new_movie_name == "":
            print("Movie name cant be empty!")
        else:
            return new_movie_name


def add_movie():
    """
    add a new movie with year and rating to the movie database
    """
    movies = storage.list_movies()
    new_movie_name = movie_name_not_empty()
    request_url = f"http://www.omdbapi.com/?apikey={API_KEY}&t={new_movie_name}"
    try:
        movie_data = requests.get(request_url).json()
        if movie_data.get("Response") == "False":
            print("Error, movie name not found, please try again.")
            return None
        else:
            movie_title = movie_data["Title"]
            movie_year = movie_data["Year"]
            movie_rating = movie_data["imdbRating"]
            movie_poster_url = movie_data["Poster"]
            if movie_title not in movies:
                storage.add_movie(movie_title, movie_year, movie_rating, movie_poster_url)
                print(f"Movie {movie_title} successfully added")
            else:
                print(f"Movie {movie_title} already exists!")

    except requests.exceptions.ConnectionError:
        print("Error: Cannot connect to the API. Check your internet connection.")
        return None


def delete_movie():
    """
    deletes a movie with inputted title from the movie database
    """
    movies = storage.list_movies()
    existing_movie_name = input("Enter movie name to delete: ")
    if existing_movie_name in movies:
        storage.delete_movie(existing_movie_name)
        print(f"Movie {existing_movie_name} successfully deleted")
    else:
        print('\033[31m' + f"Movie {existing_movie_name} doesn't exist!" + '\033[0m')


def update_movie():
    """
    updates a movie with inputted title and rating from the movie database
    """
    movies = storage.list_movies()
    existing_movie_name = input("Enter movie name to update: ")
    if existing_movie_name in movies:
        new_rating = prompt_filter_rating("new")
        storage.update_movie(existing_movie_name, new_rating)
        print(f"Movie {existing_movie_name} successfully updated")
    else:
        print('\033[31m' + f"Movie {existing_movie_name} doesn't exist!" + '\033[0m')


def stats():
    """
    prints the average rating and median rating of all the movies available in the database.
    Also prints out the best and worst rated movie.
    """
    movies = storage.list_movies()
    average_rating = sum(movie["rating"] for movie in movies.values()) / len(movies)
    print(f"Average rating: {average_rating:.2f}")

    median_rating = statistics.median(movie["rating"] for movie in movies.values())
    print(f"Median rating: {median_rating:.2f}")

    best_rating = max(movie["rating"] for movie in movies.values())
    best_rating_result = {}
    for key, value in movies.items():
        if value["rating"] == best_rating:
            best_rating_result[key] = value
            print(f"Best movie: {key} ({value["year"]}) with {value["rating"]} Rating")

    worst_rating = min(movie["rating"] for movie in movies.values())
    worst_rating_result = {}
    for key, value in movies.items():
        if value["rating"] == worst_rating:
            worst_rating_result[key] = value
            print(f"Worst movie: {key} ({value["year"]}) with {value["rating"]} Rating")


def random_movie():
    """
    prints a random movie title from the database with its year and rating
    """
    movies = storage.list_movies()
    random_movie_result = random.choice(list(movies.keys()))
    print(
        f"Random Movie: {random_movie_result} ({movies[random_movie_result]["year"]}), it's rated {movies[random_movie_result]["rating"]}")


def search_movie():
    """
    search a movie in the movie database by inputting only parts of the movie name.
    """
    similarity_percentage = 60
    movies = storage.list_movies()
    movie_name = input("Enter part of movie name: ")
    result = {}
    for key, val in movies.items():
        if movie_name.lower() in key.lower():
            result[key] = val
    if result:
        for key, value in result.items():
            print(f"{key} ({value["year"]}): {value["rating"]}")
    else:
        print(f'Movie "{movie_name}" not found. Did you mean:')
        matches = process.extract(movie_name, movies.keys(), limit=3)
        for match, score in matches:
            if score > similarity_percentage:  # Only show matches with >60% similarity
                print(f" {match}: {movies[match]} (similarity: {score}%)")


def movies_sorted_by_rating():
    """
    sorts the movie in the database according to the rating
    """
    movies = storage.list_movies()
    list_of_keys = movies.keys()
    rating_dict = {}
    for keys in list_of_keys:
        rating_dict[keys] = movies[keys]["rating"]
    list_of_sorted_movie = sorted(rating_dict.items(), key=lambda x: x[1], reverse=True)
    for key, value in list_of_sorted_movie:
        print(f"{key} ({movies[key]["year"]}): {value}")


def movies_sorted_by_year():
    """
    sorts the movie in the database according to the latest year or the newest year.
    """
    user_input = input("Do you want the latest movies first? (Y/N)")
    movies = storage.list_movies()
    list_of_keys = movies.keys()
    year_dict = {}
    for keys in list_of_keys:
        year_dict[keys] = movies[keys]["year"]
    if user_input == "Y":
        list_of_sorted_movie = sorted(year_dict.items(), key=lambda x: x[1], reverse=True)
        for key, value in list_of_sorted_movie:
            print(f"{key} ({value}): {movies[key]["rating"]}")
    elif user_input == "N":
        list_of_sorted_movie = sorted(year_dict.items(), key=lambda x: x[1], reverse=False)
        for key, value in list_of_sorted_movie:
            print(f"{key} ({value}): {movies[key]["rating"]}")
    else:
        print("Invalid input!")


def create_rating_histogram():
    """
    creates a histogram of the rating values of the movies
    """
    movies = storage.list_movies()
    list_of_keys = movies.keys()
    rating_dict = {}
    for keys in list_of_keys:
        rating_dict[keys] = movies[keys]["rating"]
    list_of_rating_values = list(rating_dict.values())
    plt.hist(list_of_rating_values)
    plt.xlabel('Rating')
    plt.ylabel('Frequency')
    plt.title('Movie Rating Histogram')
    file_to_save = input("In which file would you like to save the histogram: ")
    plt.savefig(f"{file_to_save}.png")
    plt.show()


def prompt_filter_rating(new_blank_or_minimum):
    """
    prompt the user to enter a valid input for the movie rating
    """
    while True:
        try:
            new_rating = ""
            if new_blank_or_minimum == "":
                new_rating = float(input(f"Enter movie rating (0-10): "))
            if new_blank_or_minimum == "new" or new_blank_or_minimum == "minimum":
                new_rating = float(input(f"Enter {new_blank_or_minimum} movie rating (0-10): "))
            if new_rating == "" and new_blank_or_minimum == "minimum":
                new_rating = 0
            if new_rating < 0 or new_rating > 10:
                print("Please enter a valid rating! (0-10)")
                continue
            return new_rating
        except ValueError:
            print("Invalid input. Please try again.")


def prompt_filter_year(new_start_or_end):
    """
    prompt the user to enter a valid input for the movie year
    """
    current_year = 2026
    while True:
        try:
            year = ""
            if new_start_or_end == "start" or new_start_or_end == "end":
                year = input(f"Enter the {new_start_or_end} year of the movie: ")
            if new_start_or_end == "new":
                year = input(f"Enter the year of the movie: ")
            if year == "":
                if new_start_or_end == "start":
                    year = 0
                elif new_start_or_end == "end":
                    year = current_year
                elif new_start_or_end == "new":
                    print("Invalid year input! Please try again.")
                    continue
            elif int(year) <= 0 or int(year) > current_year:
                print("Please enter a valid year!")
                continue
            return int(year)

        except ValueError:
            print("Invalid input. Please try again.")


def filter_movies():
    """
    filter the movie according to a minimum rating, start year and end year.
    """
    movies = storage.list_movies()
    minimum_rating = prompt_filter_rating("minimum")
    start_year = prompt_filter_year("start")
    end_year = prompt_filter_year("end")

    result = []
    for movie in movies:
        if movies[movie]["rating"] > minimum_rating:
            result.append(movie)
    for movie in result:
        if int(movies[movie]["year"]) < start_year:
            result.remove(movie)
    for movie in result:
        if int(movies[movie]["year"]) > end_year:
            result.remove(movie)
    for movie in result:
        print(f"{movie} ({movies[movie]["year"]}): {movies[movie]["rating"]}")


def get_movie_html(movies):
    """ get all the movies html """
    output = ''
    for movie_name, details in movies.items():
        output += '<li class="movie__item">'
        output += f'<div class="movie">'
        output += f'<img class="movie-poster" src={details["poster_url"]}title=""/>'
        output += f'<div class="movie-title">{movie_name}</div>'
        output += f'<div class="movie-year">{details["year"]}</div>'
        output += '</div>'
        output += '</li>'
    return output


def load_html():
    """ Loads a html file """
    with open("index_template.html", "r") as fileobj:
        return fileobj.read()


def replace_info(html, movie_data):
    """ Replace the placeholder with real animals info """
    return html.replace("__TEMPLATE_MOVIE_GRID__", movie_data)


def write_html(data):
    """ Write a new html """
    with open("index.html", "w") as fileobj:
        fileobj.write(data)


def generate_website():
    movies = storage.list_movies()
    html = load_html()
    movie_html = get_movie_html(movies)
    new_html = replace_info(html, movie_html)
    write_html(new_html)
    print("Website was generated successfully")


def main():
    while True:
        menu = "********** My Movies Database **********\nMenu\n0. Exit\n1. List movies\n2. Add movie\n3. Delete movie\n4. Update movie\n5. Stats\n6. Random movie\n7. Search movie\n8. Movies sorted by rating\n9. Movies sorted by year\n10. Create Rating Histogram\n11. Filter Movies\n12. Generate Website\n"

        print('\033[34m' + menu + '\033[0m')

        try:
            choice_input = int(input("Enter choice (0-12): "))

            if choice_input == 0:
                print("Bye!")
                break
            elif choice_input == 1:
                print_list_of_movies()
            elif choice_input == 2:
                add_movie()
            elif choice_input == 3:
                delete_movie()
            elif choice_input == 4:
                update_movie()
            elif choice_input == 5:
                stats()
            elif choice_input == 6:
                random_movie()
            elif choice_input == 7:
                search_movie()
            elif choice_input == 8:
                movies_sorted_by_rating()
            elif choice_input == 9:
                movies_sorted_by_year()
            elif choice_input == 10:
                create_rating_histogram()
            elif choice_input == 11:
                filter_movies()
            elif choice_input == 12:
                generate_website()
            else:
                print("Invalid choice. Please try again.")

            input("Press enter to continue")
        except Exception as e:
            print(f"Invalid input: {e}. Please try again.")


if __name__ == "__main__":
    main()
