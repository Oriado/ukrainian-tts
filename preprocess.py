from num2words import num2words
import re
from dictionaries import ABBREVIATIONS, UNITS, LETTERS, READ_AS_WORD, MONTHS, ORDINAL_ENDINGS

def number_to_words(match):
    found = match.group()
    found = int(found)
    return num2words(found, lang="uk")

def plural_form(number, forms):
    if 11 <= number % 100 <= 14:
        return forms[2]
    elif number % 10 == 1:
        return forms[0]
    elif 2<= number % 10 <=4:
        return forms[1]
    else:
        return forms[2]             

def percent_to_words(match):
    found = match.group()
    found = found.replace("%", "")
    found = int(found)
    return num2words(found, lang="uk") + " " + plural_form(found, ("відсоток", "відсотки", "відсотків"))

def time_to_words(match):
    found = match.group()
    hours, minutes = found.split(":")
    hours = int(hours)
    minutes = int(minutes)
    night = ""
    if hours == 0:
        hours = 12
        night = " ночі"
    hours_words = num2words(hours, lang="uk", to="ordinal")
    if hours_words.endswith("ий"):
        hours_words = hours_words[:-2] + "ій"
    if minutes == 0:
        return hours_words + night
    elif minutes < 10:
        return hours_words + " нуль " + num2words(minutes, lang="uk") + night
    else:
        return hours_words + " " + num2words(minutes, lang="uk") + night

def year_in_words(year, word):
    year_words = num2words(year, lang="uk", to="ordinal")
    if year_words.startswith("одна "):
        year_words = year_words[5:]
    if word == "році":
        if year_words.endswith("ий"):
            year_words = year_words[:-2] + "ому"
        elif year_words.endswith("ій"):
            year_words = year_words[:-2] + "ьому" 
    elif word == "року":
        if year_words.endswith("ий"):
            year_words = year_words[:-2] + "ого"
        elif year_words.endswith("ій"):
            year_words = year_words[:-2] + "ього"
    return year_words        

def year_to_words(match):
    found = match.group()
    year, word = found.split(" ")
    year = int(year)           
    return year_in_words(year, word) + " " + word  

def date_to_words(match):
    found = match.group()
    word = ""
    if " " in found:
        word, found = found.split(" ")
    day, month, year = found.split(".")
    day, month, year = int(day), int(month), int(year)
    if word:
        day = num2words(day, lang="uk", to="ordinal")
        if day.endswith("ий"):
            day = day[:-2] + "е"
        elif day.endswith("ій"):
            day = day[:-2] + "є"
    else:
        day = year_in_words(day, "року")    
    month = MONTHS[month - 1]
    year = year_in_words(year, "року") 
    if word:
        return word + " " + day + " " + month + " " + year + " " + "року"
    return day + " " + month + " " + year + " " + "року"

def day_month_to_words(match):
    found = match.group()
    word = ""
    if found.count(" ") == 2:
        word, day, month = found.split(" ")
    else:
        day, month = found.split(" ")
    day = int(day)
    if word:
        day = num2words(day, lang="uk", to="ordinal")
        if day.endswith("ий"):
            day = day[:-2] + "е"
        elif day.endswith("ій"):
            day = day[:-2] + "є"
        return word + " " + day + " " + month
    day = year_in_words(day, "року")
    return day + " " + month

def ordinal_to_words(match):
    found = match.group()
    number, ending = found.split("-")
    number = int(number)
    words = num2words(number, lang="uk", to="ordinal")
    forms = ORDINAL_ENDINGS[ending]
    if words.endswith("ий"):
        words = words[:-2] + forms[0]
    elif words.endswith("ій"):
        words = words[:-2] + forms[1]
    return words                    

def unit_to_words(match):
    found = match.group()
    number, short = found.split(" ")    
    number = int(number)
    forms = UNITS[short]
    word = plural_form(number, forms)
    if forms[3] == "f":
        number_words = num2words(number, lang="uk", gender="feminine")
    else:
        number_words = num2words(number, lang="uk")    
    return number_words + " " + word

def abbreviation_to_words(match):
    found = match.group()
    if found in READ_AS_WORD or found.lower() in UNITS:
        return found.lower()
    else:
        result = ""
        for letter in found:
            result = result + LETTERS[letter] + " "
        return result

def fraction_to_words(match):
    found = match.group()
    return fraction_in_words(found) 

def fraction_in_words(found):
    whole, part = found.split(",")
    whole = num2words(int(whole), lang="uk")
    rest = part.lstrip("0")
    zeros = len(part) - len(rest)
    part_words = "нуль " * zeros
    if rest:
        part_words = part_words + num2words(int(rest), lang="uk")
    return whole + " кома " + part_words.strip()      

def fraction_unit_to_words(match):
    found = match.group()
    number, short = found.split(" ")
    forms = UNITS[short]
    return fraction_in_words(number) + " " + forms[4]        

def normalize(text):
    text = re.sub(r"\b[А-ЯІЇЄҐ]{2,}\b", abbreviation_to_words, text)
    text = text.lower()
    text = re.sub(r"\b((сьогодні|завтра|вчора|учора|післязавтра|на) )?\d{1,2}\.\d{1,2}\.\d{4}", date_to_words, text)
    text = re.sub(r"\b((сьогодні|завтра|вчора|учора|післязавтра|на) )?\d{1,2} (" + "|".join(MONTHS) + r")", day_month_to_words, text)
    for short in UNITS:
        text = re.sub(r"\d+,\d+ " + short + r"\b", fraction_unit_to_words, text)
    text = re.sub(r"\d+,\d+", fraction_to_words, text)
    for short in UNITS:
        text = re.sub(r"\d+ " + short + r"\b", unit_to_words, text)
    for short, full in ABBREVIATIONS.items():
        text = re.sub(r"\b" + short + r"\b", full, text)
    text = text.replace("’", "'")
    text = text.replace("ʼ", "'")
    text = re.sub(r"\d+%", percent_to_words, text)
    text = text.replace("%", " відсотка")
    text = re.sub(r"\d{1,2}:\d{2}", time_to_words, text)
    text = re.sub(r"\d{4} (році|року|рік)", year_to_words, text)
    text = text.replace("№", "номер ")
    text = re.sub(r"\d+-(го|му|й|а|я|е|є|ї|ша|ше|га|ге|тя|тє|та|те|ма|ме)\b", ordinal_to_words, text)
    text = re.sub(r"\d+", number_to_words, text)
    return text

