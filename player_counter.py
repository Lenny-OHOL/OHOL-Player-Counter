import requests
import pandas as pd
from pathlib import Path

class table:
    column_names= [
        'Age',
        'Date',
        '0','1','2','3','4','5','6','7','8','9','10','11','12','13','14','15','16','17','18','19','20','21','22','23',
        'Daily Average'
    ]
    def __init__(self, csv_name='player_count.csv') -> None:
        self.csv_name = csv_name

        if not Path(self.csv_name).exists():
            self.make_csv()
        
        self = pd.read_csv(self.csv_name)

    def __call__(self, age, date, hour, average):
        df = pd.read_csv(self.csv_name)
        df.loc[len(df)] = [age] + [date] + hour + [average]
        df.to_csv(self.csv_name, index=False)


    def make_csv(self):
        df = pd.DataFrame(columns=table.column_names)
        df.to_csv(self.csv_name, index=False)

def player_counter(age=3):
    base_url = 'http://publicdata.onehouronelife.com/publicLifeLogData/lifeLog_bigserver2.onehouronelife.com/'
    response = requests.get(base_url)
    #Collect all references
    text = [i for i in response.text.split() if i.startswith('href')]
    #store all links with dates
    links = [i.split('>')[1].split('<')[0] for i in text]
    #remove names.txt files
    links = [i for i in links if 'names' not in i]
    #filter last 7 days, 3 links: birthDates.txt, eveApril.txt, statsCheckpoint.txt are not important
    links = links[-17:-3]

    #status = N means normal, status = D means donkeytown
    total_total = 0
    for date in links:
        response = requests.get(base_url + date)
        text = response.text.splitlines()
        deaths = [0] * 24
        start_time = 0
        hour = 0
        for line in text:
            split_line = line.split()
            if start_time == 0:
                 start_time = int(split_line[1])
            if split_line[0] == 'D' and float(split_line[4].split('=')[1]) > age:
                if int(split_line[1]) - start_time < 3600 * (hour+1):
                     deaths[hour] += 1
                else:
                     hour += 1
                     deaths[hour] += 1
        print(date.split('_')[2])
        print(deaths)

        #Calculate the daily average
        total_deaths = 0
        non_zero = 0
        for i in deaths:
             total_deaths += i
             if i != 0:
                  non_zero += 1

        player_count = table()
        player_count(age, '12/'+date.split('_')[2], deaths, total_deaths/non_zero)

        print(f'Daily average = {total_deaths/non_zero}')

        total_total += total_deaths/non_zero

    print(f'Two Week Average = {total_total/14}')
            
        



    return


def unique_player_counter():
    base_url = 'http://publicdata.onehouronelife.com/publicLifeLogData/lifeLog_bigserver2.onehouronelife.com/'
    response = requests.get(base_url)
    #Collect all references
    text = [i for i in response.text.split() if i.startswith('href')]
    #store all links with dates
    links = [i.split('>')[1].split('<')[0] for i in text]
    #remove names.txt files
    links = [i for i in links if 'names' not in i]
    #filter last 7 days, 3 links: birthDates.txt, eveApril.txt, statsCheckpoint.txt are not important
    links = links[-180:-3]

    #status = N means normal, status = D means donkeytown
    all_account_hashes = {}

    players = {}
    for index, date in enumerate(links):
        print(index)
        response = requests.get(base_url + date)
        text = response.text.splitlines()

        for line in text:
            split_line = line.split()

            if split_line[0] == 'D':
                all_account_hashes.setdefault(split_line[3], 0)
                all_account_hashes[split_line[3]] += 1

    print('done')
    for key, value in all_account_hashes.items():
        with Path('all_account_hashes.txt').open('a') as file:
            file.write(f'{key}:{value}\n')

    unique_old_players = set()
    #examine last 14 days
    links = links[-14:]

    for date in links:
        response = requests.get(base_url + date)
        text = response.text.splitlines()

        for line in text:
            split_line = line.split()

            if split_line[0] == 'D' and all_account_hashes[split_line[3]] > 24:
                unique_old_players.add(split_line[3])

    print(len(unique_old_players))


if __name__ == "__main__":
      age = int(input('Enter Age:'))
      player_counter()
      #unique_player_counter()