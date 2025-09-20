
import streamlit as st
import pandas as pd

# Laad dataset
@st.cache_data
def load_data():
    df = pd.read_csv("gen1_to_3_pokemon.csv")
    return df

df = load_data()

def geef_feedback(guess, target):
    feedback = {}

    feedback['type1'] = (
        'groen' if guess['type1'] == target['type1']
        else 'oranje' if guess['type1'] == target['type2']
        else 'rood'
    )

    feedback['type2'] = (
        'groen' if guess['type2'] == target['type2']
        else 'oranje' if guess['type2'] == target['type1']
        else 'rood'
    )

    feedback['evolution_stage'] = 'groen' if guess['evolution_stage'] == target['evolution_stage'] else 'rood'
    feedback['fully_evolved'] = 'groen' if guess['fully_evolved'] == target['fully_evolved'] else 'rood'
    feedback['generation'] = 'groen' if guess['generation'] == target['generation'] else 'rood'

    guess_colors = str(guess['color']).split(', ')
    target_colors = str(target['color']).split(', ')
    feedback['color'] = (
        'groen' if set(guess_colors) == set(target_colors)
        else 'oranje' if any(c in target_colors for c in guess_colors)
        else 'rood'
    )

    guess_habitats = str(guess['habitat']).split(', ')
    target_habitats = str(target['habitat']).split(', ')
    feedback['habitat'] = (
        'groen' if set(guess_habitats) == set(target_habitats)
        else 'oranje' if any(h in target_habitats for h in guess_habitats)
        else 'rood'
    )

    return feedback

def kleur_feedback_cellen(row):
    feedback = st.session_state.get('row_feedback', {}).get(row.name, {})
    styles = []
    for col in row.index:
        if col == 'naam':
            styles.append('')
        else:
            kleur = feedback.get(col, '')
            stijl = {
                'groen': 'background-color: #8BC34A; color: black;',
                'oranje': 'background-color: #FFC107; color: black;',
                'rood': 'background-color: #F44336; color: white;'
            }.get(kleur, '')
            styles.append(stijl)
    return styles

# Initializeer game state
if 'target' not in st.session_state:
    st.session_state['target'] = df.sample(1).iloc[0]
    st.session_state['spel_log'] = []
    st.session_state['row_feedback'] = {}
    st.session_state['poging'] = 0

st.title("🎮 Pokédle")
st.write("Raad de geheime Pokémon uit Generatie 1–3.")

guess_name = st.text_input("Voer een Pokémonnaam in:")

if st.button("Raad"):
    if guess_name.lower() not in df['name'].values:
        st.warning("❌ Niet gevonden. Probeer opnieuw.")
    else:
        st.session_state['poging'] += 1
        guess = df[df['name'] == guess_name.lower()].iloc[0]
        target = st.session_state['target']
        feedback = geef_feedback(guess, target)

        row_index = len(st.session_state['spel_log'])
        st.session_state['row_feedback'][row_index] = feedback

        st.session_state['spel_log'].append({
            'naam': guess['name'],
            'type1': guess['type1'],
            'type2': guess['type2'],
            'evolution_stage': guess['evolution_stage'],
            'fully_evolved': guess['fully_evolved'],
            'generation': guess['generation'],
            'color': guess['color'],
            'habitat': guess['habitat']
        })

        if guess['name'] == target['name']:
            st.success(f"🎉 Correct! Je raadde de Pokémon in {st.session_state['poging']} poging(en): {target['name'].capitalize()}")
        else:
            st.info("Probeer het nog eens!")

# Toon voortgangstabel
if st.session_state['spel_log']:
    df_log = pd.DataFrame(st.session_state['spel_log'])
    styled = df_log.style.apply(kleur_feedback_cellen, axis=1)
    st.write(styled.to_html(), unsafe_allow_html=True)
