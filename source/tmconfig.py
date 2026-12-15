class TMConfig:

    title = u"Wall-E Street : l'agent IA qui trade sur les actions de l'IA"
    first_name = 'Quentin'
    last_name = 'Magnenat'
    author = f'{first_name} {last_name}'
    year = u'2026'
    month = u'Décembre'
    seminary_title = u'Agents IA'
    tutor = u"Cédric Donner et Johan Jobin"
    release = "Version intermédiaire"
    repository_url = "https://github.com/qmagnenat-ops/TM-informatique"

    @classmethod
    def date(cls):
        return cls.month + " " + cls.year

tmconfig = TMConfig()