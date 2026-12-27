from streamlit.testing.v1 import AppTest
from pathlib import Path

def test_dashboard():
    app=AppTest.from_file(str(Path(__file__).with_name('app.py')),default_timeout=45).run()
    def check():
        assert not app.exception, app.exception
        print(app.radio[0].value,len(app.get('plotly_chart')), [x.value for x in app.metric])
    check()
    assert app.metric[0].value=='135'
    app.selectbox[0].select('Undernourishment (PoU)').run()
    check()
    assert app.metric[0].value=='166'
    app.selectbox[1].select('2000-2002').run()
    check()
    for section in app.radio[0].options[1:]:
        app.radio[0].set_value(section).run()
        check()
        if section=='Income & access':
            assert app.metric[0].value=='130'
            app.selectbox[0].select('2014-2016').run()
            check()
        if section=='Food prices':
            app.slider[0].set_value((2022,2023)).run()
            check()
        if section=='Inequality':
            app.radio[1].set_value('Producer size').run()
            check()
            app.selectbox[1].select(24246).run()
            check()

if __name__=='__main__':
    test_dashboard()

