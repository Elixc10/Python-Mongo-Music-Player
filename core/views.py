import os
from bson import ObjectId
from django.shortcuts import render, redirect
from django.contrib.auth import logout
from music_player_sys import settings
from .forms import SongUploadForm
from .db import songs_collection
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm 
from django.contrib.auth import login


# DASHBOARD VIEW
def dashboard(request):
    title_query = request.GET.get('title', '').strip()
    artist_query = request.GET.get('artist', '').strip()

    genre_queries = request.GET.getlist('genre')

    language_query = request.GET.get('language', '').strip()

    start_year_query = request.GET.get('start_year', '').strip()
    end_year_query = request.GET.get('end_year', '').strip()

    available_languages = sorted(songs_collection.distinct("language"))

    mongo_query = {}

    if title_query:
        mongo_query['title'] = {'$regex': title_query, '$options': 'i'}
    if artist_query:
        mongo_query['artist'] = {'$regex': artist_query, '$options': 'i'}

    if genre_queries:
        mongo_query['genre'] = {'$all': genre_queries}

    if language_query:
        mongo_query['language'] = language_query

    year_bounds = {}
    if start_year_query:
        try:
            year_bounds['$gte'] = int(start_year_query)
        except ValueError:
            pass

    if end_year_query:
        try:
            year_bounds['$lte'] = int(end_year_query)
        except ValueError:
            pass

    if year_bounds:
        mongo_query['year_released'] = year_bounds

    songs_data = list(songs_collection.find(mongo_query))

    for song in songs_data:
        song['id'] = str(song['_id'])
        song['file_url'] = song.get('file_url', '')
        song['title'] = song.get('title', 'Unknown Title')

    if 'HX-Request' in request.headers:
        if request.GET.get('sidebar') == 'true':
            return render(request, 'core/main_library_snippet.html', {
                'songs': songs_data,
                'available_languages': available_languages
            })
        else:
            return render(request, 'core/song_list_snippet.html', {
                'songs': songs_data,
                'available_languages': available_languages
            })
    else:
        return render(request, 'core/dashboard.html', {
            'songs': songs_data,
            'available_languages': available_languages
        })

# UPLOAD VIEW
@login_required
def upload_song(request):

    available_languages = sorted(songs_collection.distinct("language"))

    if request.method == 'POST':
        form = SongUploadForm(request.POST, request.FILES)
        if form.is_valid():
            audio_instance = form.save()
            file_url = audio_instance.file.url

            raw_artists = request.POST.getlist('artist_additional')
            artists_list = []
            for artist in raw_artists:
                cleaned_name = artist.strip()
                if cleaned_name: artists_list.append(cleaned_name)
                
            if not artists_list:
                artists_list = ["Unknown Artist"]

            selected_language = request.POST.get('language_dropdown', '').strip()
            custom_language = request.POST.get('language_custom', '').strip()
            
            if selected_language == 'ADD_NEW' and custom_language:
                final_language = custom_language.title()
            else:
                final_language = selected_language

            song_document = {
                "title": form.cleaned_data['title'],
                "artist": artists_list,
                "genre": form.cleaned_data['genre'],
                "language": final_language,
                "year_released": form.cleaned_data['year_released'],
                "file_url": file_url,
                "uploaded_by": request.user.username
            }

            songs_collection.insert_one(song_document)
            return redirect('dashboard')
    else:
        form = SongUploadForm()

    return render(request, 'core/upload.html', {
        'form': form,
        'available_languages': available_languages
    })

# DELETE VIEW
def delete_song(request, song_id):
    song = songs_collection.find_one({"_id": ObjectId(song_id)})
    if song:
        if song.get('uploaded_by') == request.user.username:
            relative_file_path = song['file_url'].lstrip('/')
            absolute_file_path = os.path.join(settings.BASE_DIR, relative_file_path)
            if os.path.exists(absolute_file_path):
                os.remove(absolute_file_path)

            songs_collection.delete_one({"_id": ObjectId(song_id)})
            return redirect('yours_page')
        else:
            return redirect('dashboard')

    return redirect('dashboard')

#LOGOUT VIEW
def custom_logout_view(request):
    logout(request)
    return redirect('dashboard')

#YOURS VIEW
@login_required
def yours_page(request):
    user_songs = list(songs_collection.find({"uploaded_by": request.user.username}))
    
    for song in user_songs:
        song['id'] = str(song['_id'])

    if 'HX-Request' in request.headers:
        return render(request, 'core/yours.html', {'songs': user_songs})
    else:
        all_library_songs = list(songs_collection.find({}))
        for song in all_library_songs:
            song['id'] = str(song['_id'])
            
        available_languages = sorted(songs_collection.distinct("language"))

        return render(request, 'core/dashboard.html', {
            'songs': all_library_songs,
            'user_songs': user_songs,
            'available_languages': available_languages,
            'load_yours': True 
        })

#UPDATE VIEW
@login_required
def update_song(request, song_id):
    song = songs_collection.find_one({"_id": ObjectId(song_id)})
    available_languages = sorted(songs_collection.distinct("language"))
    
    if not song or song.get('uploaded_by') != request.user.username:
        return redirect('dashboard')

    if request.method == 'POST':
        form = SongUploadForm(request.POST, request.FILES)

        form.fields['file'].required = False
        
        if form.is_valid():
            raw_artists = request.POST.getlist('artist_additional')
            artists_list = []
            
            for artist in raw_artists:
                cleaned_name = artist.strip()
                if cleaned_name:
                    artists_list.append(cleaned_name)
            
            if not artists_list:
                artists_list = ["Unknown Artist"]

            selected_language = request.POST.get('language_dropdown', '').strip()
            custom_language = request.POST.get('language_custom', '').strip()
            
            if selected_language == 'ADD_NEW' and custom_language:
                final_language = custom_language.title()
            else:
                final_language = selected_language

            update_data = {
                "title": form.cleaned_data['title'],
                "artist": artists_list,
                "genre": form.cleaned_data['genre'],
                "language": final_language,
                "year_released": form.cleaned_data['year_released'],
            }

            if request.FILES.get('file'):
                audio_instance = form.save()
                update_data["file_url"] = audio_instance.file.url

            songs_collection.update_one(
                {"_id": ObjectId(song_id)},
                {"$set": update_data}
            )

            return redirect('/yours/')
            
    else:

        initial_data = {
            'title': song.get('title'),
            'artist_initial': song.get('artist')[0] if song.get('artist') else '',
            'year_released': song.get('year_released'),
            'genre': song.get('genre'),
            'language': song.get('language') if song.get('language') in ['English', 'Filipino', 'Korean', 'Japanese', 'Chinese'] else 'Other',
            'other_language': song.get('language') if song.get('language') not in ['English', 'Filipino', 'Korean', 'Japanese', 'Chinese'] else ''
        }
        form = SongUploadForm(initial=initial_data)
        form.fields['file'].required = False
        
    return render(request, 'core/update.html', {
        'form': form,
        'song': song,
        'available_languages': available_languages
        })

#REGISTER VIEW
def register_user(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user_instance = form.save()
            login(request, user_instance)
            return redirect('dashboard')
    else:
        form = UserCreationForm()
    return render(request, 'registration/register.html',{'form': form})

#SONG DETAIL VIEW
def song_detail(request, song_id):
    song = songs_collection.find_one({"_id": ObjectId(song_id)})
    if not song:
        return redirect('dashboard')
    
    song['id'] = str(song['_id'])
    source_origin = request.GET.get('src', '').strip()
    search_query_string = request.META.get('QUERY_STRING', '')


    if 'HX-Request' in request.headers:
        return render(request, 'core/song_detail.html', {
            'song': song,
            'source_origin': source_origin,
            'search_query_string': search_query_string
        })
    else:
        return render(request, 'core/dashboard.html', {'songs': [song]})
