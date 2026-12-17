from MathCalc import MoteurCalcul, InterpreteurNaturel
m = MoteurCalcul()
nlp = InterpreteurNaturel(m)
tests = [
    'combien font 25 + 37 * 2',
    'résous 2x + 5 = 15',
    'trouve x pour x^2 - 5x + 6 = 0',
    'dérivée de x^2 + 3x + 2',
    'intégrale de x^2 de 0 à 2',
    'moyenne de 1 2 3 4 5',
    'énergie cinétique de masse 2 vitesse 3',
    'force de masse 5 accélération 2',
    'particule dans une boîte n=1 masse 9.11e-31 L=1e-10',
    'convertir 100 cm en m',
    'constante c',
    'incertitude heisenberg dx=1e-10 dp=1e-20',
    'hydrogène n=3',
    'salut comment ça va',
]
for t in tests:
    domaine, commande, params = nlp.interpreter(t)
    if domaine:
        res = nlp.executer(domaine, commande, params)
        first = res.split('\n')[0][:100]
        print(f'✅ [{domaine}] {t} -> {first}')
    else:
        print(f'❌ {t}  (non reconnu)')
