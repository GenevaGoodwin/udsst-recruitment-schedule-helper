from drafter import *
from dataclasses import dataclass

@dataclass
class Time:
    start: str
    end: str
@dataclass
class Course:
    name: str
    time: Time
    
@dataclass
class Activity:
    name: str
    time: Time
@dataclass
class TeamMember:
    name: str
    courses: list[Course]
@dataclass
class Availability:
    activity_name: str
    team_availability: list[str]
@dataclass
class State:
    team: list[TeamMember]
    activities: list[Activity]
    active_member: TeamMember
    team_availability: list[Availability]
    
def time_checker (time: str) -> bool:
    
    """Checks whther the entered time is in the correct format."""
    
    if time[0] == "8" or time[0] == "9":
        if len(time) == 4:
            if time[1:2] == ":" and time[2:4].isdigit():
                return True
            else:
                return False
    if len(time) == 5:
        if time[0:2].isdigit() and time[2:3] == ":" and time[3:5].isdigit():
            return True
        else:
            return False
    else:
        return False

assert_equal(time_checker("isanf"), False)
assert_equal(time_checker("8:00"), True)
assert_equal(time_checker("13:00"), True)


def single_activity_availability_checker (activity: Activity, team_member:TeamMember) -> str:
    
    """Checks whther one team_member is available for one activity."""
    
    available = True
    if not team_member.courses:
        return team_member.name 
    for course in team_member.courses:
        if course.time.start < activity.time.start and course.time.end < activity.time.start:
            available = True
        elif course.time.start > activity.time.end and course.time.end > activity.time.end:
            available = True
        elif course.time.start > activity.time.start and course.time.start < activity.time.end:
            return team_member.name + " must leave early."
        elif course.time.start < activity.time.start and course.time.end > activity.time.start:
            return team_member.name + " must arrive late."
        elif course.time.start <= activity.time.start and course.time.end >= activity.time.end:
            return team_member.name + " must miss the entire activity."
        elif course.time.start >= activity.time.start and course.time.end <= activity.time.end:
            return "Probably has to miss entire activity, but talk to " + team_member.name
    return team_member.name + " is available!"
            
assert_equal(single_activity_availability_checker(Activity("Scavenger Hunt", Time("12:00", "14:00")), TeamMember("Geneva", [Course("CICS108", Time("13:00", "13:55"))])), "Geneva must leave early.")

          
def activity_checker (state: State) -> list[Availability]:
    
    """Updates team_availability in State."""
    
    current_team_availability = []
    state.team_availability = []
    if not state.team:
        return current_team_availability
    if not state.activities:
        return current_team_availability
    for activity in state.activities:
        current_team_availability = []
        for team_member in state.team:
            current_team_availability.append(single_activity_availability_checker(activity, team_member) + "\n")
        state.team_availability.append(Availability(activity.name, current_team_availability))
    return state.team_availability

assert_equal(activity_checker(State([TeamMember("Geneva", [Course("CISC 108", Time("15:00", "15:55"))]),
                                           TeamMember("Abby", [Course("INTR 101", Time("00:00", "00:00")), Course("HONR", Time("00:00", "00:00"))]),
                                           TeamMember("Ava", [Course("BLAH", Time("00:00", "00:00"))])],
                                          [Activity("Scavenger Hunt", Time("14:55", "16:00"))], "", [])), [Availability("Scavenger Hunt", ["Geneva must leave early.\n", "Abby is available!\n", "Ava is available!\n"])])

assert_equal(activity_checker(State([],[Activity("Scavenger Hunt", Time("14:55", "16:00"))], "", [])), []) 
assert_equal(activity_checker(State([TeamMember("Geneva", [Course("CISC 108", Time("15:00", "15:55"))])], [], "", [])), []) 

def parse_team_availabilities (team_availabilities: list[Availability]) -> str:
    
    """Takes in a list of Availability and turns it into one string to be displayed on the veiw availability page"""
    
    total_availability_str = ""
    availability_str = ""
    if not team_availabilities:
        return "Uh-oh: Please make sure you've entered at least one Team Member and at least one Activity to view group availability."
    for availability in team_availabilities:
        availability_str = availability.activity_name + ": " 
        for team_member_availability in availability.team_availability:
            availability_str = availability_str + team_member_availability
        total_availability_str = total_availability_str + availability_str.rstrip(",") + "\n"
    return total_availability_str
assert_equal(parse_team_availabilities([]), "Uh-oh: Please make sure you've entered at least one Team Member and at least one Activity to view group availability.")
assert_equal(parse_team_availabilities([Availability("Scavenger Hunt", ["Geneva must leave early.\n", "Abby is available!\n", "Ava is available!\n"])]), "Scavenger Hunt: Geneva must leave early.\nAbby is available!\nAva is available!\n")

def string_of_team_members (state:State) -> str:
    
    """Takes in State and turns state.team into a singular formatted str."""
    
    team_members = ""
    for member in state.team:
        team_members = team_members + member.name + ": "
        for course in member.courses:
            team_members = team_members + (course.name + ":" + course.time.start + "," + course.time.end) + "\n"
    return team_members
assert_equal(string_of_team_members(State([TeamMember("Geneva", [Course("CISC 108", Time("3:00", "3:55"))]),
                                           TeamMember("Abby", [Course("INTR 101", Time("000", "000")), Course("HONR", Time("000", "000"))]),
                                           TeamMember("Ava", [Course("BLAH", Time("000", "000"))])],
                                          [], "", [])), "Geneva: CISC 108:3:00,3:55\nAbby: INTR 101:000,000\nHONR:000,000\nAva: BLAH:000,000\n")


@route
def add_member (state: State) -> Page:
    return Page(state, ["Enter Full Name:", TextBox("member_name"),
                        Button("Submit Name", "submit_member"),
                        Button ("Return to Homepage", "index")])
    
@route
def submit_member (state: State, member_name:str) -> Page:
    state.active_member = TeamMember(member_name, [])
    return submitted_name(state)

@route
def submitted_name (state:State) -> Page:
    return Page(state, [bold("Name Submitted!\n"), Button("Now Add Class", "add_course")])

@route
def add_course (state: State) -> Page:
    return Page(state, ["Class Name:", TextBox("class_name"),
                        "Class Start Time (24 hour clock):", TextBox("class_start"),
                        "Class End Time(24 hour clock):", TextBox("class_end"),
                        Button("Submit Class", "submit_course"),
                        Button("Return to Homepage", "index")
                        ])
@route
def class_time_user_error (state: State) -> Page:
    return Page(state, [bold(change_color("FORMAT ERROR: Please check your start and end time and make sure they are in military time.", "crimson")),
                        "\n", "For example 2:00 pm should be 14:00, 8:00 am should be 08:00.", "\n",
                        "Class Name:", TextBox("class_name"),
                        "Class Start Time (24 hour clock):", TextBox("class_start"),
                        "Class End Time(24 hour clock):", TextBox("class_end"),
                        Button("Submit Class", "submit_course"),
                        Button("Return to Homepage", "index")
                        ])
@route
def activity_time_user_error (state: State) -> Page:
    return Page(state, [bold(change_color("FORMAT ERROR: Please check your start and end time and make sure they are in military time.", "crimson")),
                        "\n", "For example 2:00 pm should be 14:00, 8:00 am should be 08:00.", "\n",
                        "Activity Name:", TextBox("activity_name"),
                        "Activity Start Time:", TextBox("activity_start"),
                        "Activity End Time:", TextBox("activity_end"),
                        Button("Submit Activity", "submit_activity"), Button("Return to Homepage", "index")
                        ])



@route
def submit_course (state:State, class_name: str, class_start: str, class_end: str) -> Page:
    new_course = Course(class_name, Time(class_start, class_end))
    if time_checker(class_start) and time_checker(class_end):
        state.active_member.courses.append(new_course)
        if state.active_member not in state.team:
            state.team.append(state.active_member)
        return add_course(state)
    else:
        return class_time_user_error(state)


@route
def view_group_availability (state: State) ->Page:
        return Page(state, [parse_team_availabilities(activity_checker(state)),
                Button("Return to Homepage", "index")
                        ])
@route
def add_to_main_schedule (state: State) -> Page:
    return Page(state, ["Activity Name:", TextBox("activity_name"),
                        "Activity Start Time:", TextBox("activity_start"),
                        "Activity End Time:", TextBox("activity_end"),
                        Button("Submit Activity", "submit_activity"), Button("Return to Homepage", "index")
                        ])

@route
def submit_activity (state:State, activity_name: str, activity_start: str, activity_end: str) -> Page:
    new_activity = Activity(activity_name, Time(activity_start, activity_end))
    if time_checker(activity_start) and time_checker(activity_end):
        state.activities.append(new_activity)
        return add_to_main_schedule(state)
    else:
        return activity_time_user_error(state)


@route
def view_team_members (state: State) -> Page:
    return Page(state, ["Team Members:", string_of_team_members(state), "\n", Button("Return to Homepage", "index")])

@route
def index (state: State) -> Page:
    return Page(state, [Button("Add Team Member", "add_member"),
                        Button("Add Main Schedule", "add_to_main_schedule"), "\n",
                        Button("View Group Availability", "view_group_availability"),
                        Button("View Team Members", "view_team_members")])
        
start_server(State([],[],"",[]))
