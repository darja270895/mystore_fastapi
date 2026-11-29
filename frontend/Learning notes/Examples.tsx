import {Component, useState} from "react";
import {AppLayout} from "../src/components/ui/AppLayout";
import AppMain from "../src/components/app-main/AppMain";

// _____________________________________________________________________________________________________________________
// PROPS PRACTICING
// _____________________________________________________________________________________________________________________

interface WhoAmIProps {
    name: { firstname: string; surname: string; };
    link: string;
}

//Function

//Component
function WhoAmIFunct({name, link}: WhoAmIProps) {
    const [years, setYears] = useState(0) //hook
    const nextYear = () => {
        setYears(years + 1)
    }

    const updateProfession(event){
        setProfession(event.target.value)
    }


    const[profession, setProfession] = useState('')

    return (
        <>
            {/*onClick*/}
            <button onClick={nextYear}>+++</button>
            <div className="bio-card-top-right">
                <h3 className="text-sm font-semibold text-gray-900">made
                    by {name.firstname} {name.surname}, {years} y.o.</h3>
                <a className="text-xs text-gray-500" href={link}>My linkedIn</a>
            </div>
            {/*onChange*/}
            <h1>Hello {profession}</h1>
            <input type='text' onChange={updateState}/>

        </>
    )
}

function App() {
    return (
        <div>
            {<WhoAmIFunct name={{firstname: 'Daria', surname: 'Harashchenia'}}
                          link="https://www.linkedin.com/in/daria-harashchenia-949081107/"/>}
        </div>
    );
}

// _____________________________________________________________________________________________________________________
// CLASS COMPONENTS FUNCTIONAL CONPONENTS
// _____________________________________________________________________________________________________________________

// Old style Class Component + SetState
class WhoAmIClass extends Component {
    constructor(props) {
        super(props);
        // состояние
        this.state = {
            years: 27
        }
    }

    nextYear = () => {
        this.setState(
            {
                years: this.state.years + 1
            }
        )
    }

    render() {
        const {firstname, surname, link} = this.props;
        return (
            <>
                <button onClick={this.nextYear}>+++</button>
                <div className="bio-card-top-right">
                    <h3 className="text-sm font-semibold text-gray-900">made by {firstname} {surname}, age
                        - {this.state.years}</h3>
                    <a className="text-xs text-gray-500" href={link}>My linkedIn</a>
                </div>
            </>
        )
    }
}

interface WhoAmIProps {
    name: [firstname: string, surname: string],
    link: string
}

// New style Function Component
function WhoAmIFunct({name, link}: WhoAmIProps) {
    const [years, setYears] = useState(27)
    const nextYear = () => {
        setYears(years + 1)
    }
    return (
        <>
            <button onClick={nextYear}>+++</button>
            <div className="bio-card-top-right">
                <h3 className="text-sm font-semibold text-gray-900">made
                    by {name.firstname} {name.surname}, {years} y.o.</h3>
                <a className="text-xs text-gray-500" href={link}>My linkedIn</a>
            </div>
        </>
    )
}

function App() {
    return (
        <div>
            <WhoAmIClass firstname='Daria' surname='Harashchenia'
                         link="https://www.linkedin.com/in/daria-harashchenia-949081107/"/>

            <WhoAmIFunct name={{firstname: 'Daria', surname: 'Harashchenia'}}
                         link="https://www.linkedin.com/in/daria-harashchenia-949081107/"/>
        </div>
    )

// onChange test
import {Component, useState} from "react";


export function TestComponent () {
    const [profession, setProfession] = useState('')
    function updateProfession(e) {
        // setProfession(event.target.value)
        setProfession(e.target.value)
    }
    return (
        <>
            {/*onChange*/}
            <h1>Hello {profession}</h1>
            <input type='text' onChange={updateProfession}/>
        </>
    )
}