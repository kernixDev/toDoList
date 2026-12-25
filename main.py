import pygame
import json
from datetime import datetime
import os

os.chdir(os.path.dirname(os.path.abspath(__file__)))


class Button:
    def __init__(
        self,
        x,
        y,
        w,
        h,
        text=None,
        category=None,
        dueDate=None,
        priority=0,
        description=None,
        center=True,
        size=20,
        overdue=False,
    ):
        self.x = x
        self.y = y
        self.w = w
        self.h = h
        self.rect = pygame.Rect(x, y, w, h)
        self.text = text
        self.font = pygame.font.Font(None, size)
        self.category = category
        self.dueDate = dueDate
        self.priority = priority
        self.center = center
        self.alpha = 128
        self.description = description
        self.overdue = overdue

    def draw(self, screen, color="#222533", scrollOffset=0):
        rect = self.rect.move(0, -scrollOffset)
        pygame.draw.rect(screen, color, rect)
        desc = False

        textColor = "#EFBF04" if self.priority else "#E5E7EB"

        if self in viewTaskButtons.values() or self in historyButtons.values():
            if color == "#8B7CF6":
                if self.description != "":
                    text = self.description
                    desc = True

        if not desc:
            text = self.text

        text_surface = self.font.render(text, True, textColor)
        if self.center:
            text_rect = text_surface.get_rect(center=rect.center)
        else:
            text_rect = text_surface.get_rect(
                midleft=(rect.left + 10, (rect.top + rect.bottom) / 2)
            )
            text_surface.set_alpha(self.alpha)
        screen.blit(text_surface, text_rect)

        dueDateColor = "#E5E7EB" if not self.overdue else "#FF0000"
        dueDate_surface = self.font.render(self.dueDate, True, dueDateColor)
        dueDate_rect = dueDate_surface.get_rect(bottomleft=(rect.left + 10, rect.bottom - 10))
        dueDate_surface.set_alpha(128)
        screen.blit(dueDate_surface, dueDate_rect)

        category_surface = self.font.render(self.category, True, "#E5E7EB")
        category_rect = category_surface.get_rect(bottomleft=(rect.left + 10, rect.top + 20))
        category_surface.set_alpha(64)
        screen.blit(category_surface, category_rect)

    def __str__(self):
        return f"Button x: {self.x}, y: {self.y}, w: {self.w}, h: {self.h}, text: {self.text}, category: {self.category}, dueDate: {self.dueDate}, priority: {self.priority}"


pygame.init()
pygame.display.set_caption("Tasks")

scrollOffset = 0
scrollSpeed = 30

tab = "viewTasks"


def load():
    """
    Loads and returns the json content of tasks.json
    """
    with open("tasks.json", "r") as f:
        data = json.load(f)

    return data


try:
    data = load()

except FileNotFoundError:
    with open("tasks.json", "w") as f:
        f.write("[\n]")
    data = load()


def hover(button, scrollOffset=0):
    """
    Changes rectangle color upon hovering
    """
    rect = button.rect.move(0, -scrollOffset)

    if button == priorityButton:
        color = "#00AA00" if isPriority else "#AA0000"
    else:
        color = "#8B7CF6" if rect.collidepoint(pygame.mouse.get_pos()) else "#222533"

    button.draw(screen, color, scrollOffset)


def resetText():
    """
    Resets the text dictionary
    """
    global text, isPriority, category

    text = {}

    taskNameButton.text = "Name"
    categoryButton.text = "Category"
    dueDateButton.text = "Due Date (YYYY/MM/DD)"
    descriptionButton.text = "Description"
    isPriority = False
    category = ""

    for button in addTaskButtons[:4]:
        button.alpha = 128


def saveTask(text: dict):
    global offsety, historyOffsety
    global tab

    try:
        datetime.strptime(text[3], "%Y/%m/%d")
        _dueDate = text[3]
    except:
        _dueDate = ""

    try:
        task = {
            "id": max([task["id"] for task in data], default=0) + 1,
            "name": text[1],
            "category": text.get(2, ""),
            "dueDate": _dueDate,
            "description": text.get(4, ""),
            "priority": isPriority,
            "completed": 0,
        }

        data.append(task)

        with open("tasks.json", "w") as f:
            json.dump(data, f, indent=4)

        if task["category"] != "":
            category = f"#{task['category']}"
        else:
            category = ""

        load()

        if task["dueDate"] != "":
            try:
                due_date = datetime.strptime(task["dueDate"], "%Y/%m/%d").date()
                if due_date <= datetime.now().date():
                    historyButtons[task["id"]] = Button(
                        offsetx,
                        offsety,
                        620,
                        75,
                        task["name"],
                        category,
                        task["dueDate"],
                        task["priority"],
                        task["description"],
                        overdue=True,
                    )
                    historyOffsety += 75 + 5

            except:
                viewTaskButtons[task["id"]] = Button(
                    offsetx,
                    offsety,
                    620,
                    75,
                    task["name"],
                    category,
                    task["dueDate"],
                    task["priority"],
                    task["description"],
                )
                offsety += 75 + 5
        else:
            viewTaskButtons[task["id"]] = Button(
                offsetx,
                offsety,
                620,
                75,
                task["name"],
                category,
                task["dueDate"],
                task["priority"],
                task["description"],
            )
            offsety += 75 + 5

        resetText()

    except:
        pass

    tab = "viewTasks"


offsetx = 90
offsety = 10
historyOffsety = 10
viewTaskButtons: dict = {}
historyButtons: dict = {}


def resetButtons():
    global offsetx, offsety, historyOffsety, viewTaskButtons, historyButtons
    offsetx = 90
    offsety = 10
    historyOffsety = 10
    viewTaskButtons.clear()
    historyButtons.clear()


def loadButtons():
    global offsetx, offsety, historyOffsety, viewTaskButtons, historyButtons
    for task in data:
        if task["category"] != "":
            category = f"#{task['category']}"
        else:
            category = task["category"]

        overdue = False
        if task["dueDate"] != "":
            due_date = datetime.strptime(task["dueDate"], "%Y/%m/%d").date()
            overdue = due_date <= datetime.now().date()
            if not overdue and not task["completed"]:
                viewTaskButtons[task["id"]] = Button(
                    offsetx,
                    offsety,
                    620,
                    75,
                    task["name"],
                    category,
                    task["dueDate"],
                    task["priority"],
                    task["description"],
                )
                offsety += 75 + 5

        else:
            if not task["completed"]:
                viewTaskButtons[task["id"]] = Button(
                    offsetx,
                    offsety,
                    620,
                    75,
                    task["name"],
                    category,
                    task["dueDate"],
                    task["priority"],
                    task["description"],
                )
                offsety += 75 + 5

        isOverdue = overdue and not task["completed"]
        if task["completed"] or overdue:
            historyButtons[task["id"]] = Button(
                offsetx,
                historyOffsety,
                620,
                75,
                task["name"],
                category,
                task["dueDate"],
                task["priority"],
                task["description"],
                overdue=isOverdue,
            )
            historyOffsety += 75 + 5


resetButtons()
loadButtons()

screen = pygame.display.set_mode((720, 400))
clock = pygame.time.Clock()

addTaskButton = Button(10, 10, 75, 75, "Add task")
viewTasksButton = Button(10, 90, 75, 75, "View tasks")
viewHistoryButton = Button(10, 170, 75, 75, "History")
switchTabButtons = [addTaskButton, viewTasksButton, viewHistoryButton]

last_delete = 0
typing = 0
text: dict = {}
taskNameButton = Button(90, 10, 620, 75, "Name", center=False, size=30)
categoryButton = Button(90, 90, 620, 75, "Category", center=False, size=30)
dueDateButton = Button(90, 170, 620, 75, "Due Date (YYYY/MM/DD)", center=False, size=30)
descriptionButton = Button(90, 250, 620, 75, "Description", center=False, size=30)
priorityButton = Button(10, 250, 75, 75, "Priority")
isPriority = False
saveTaskButton = Button(90, 330, 620, 60, "Save Task", center=True, size=30)
addTaskButtons = [taskNameButton, categoryButton, dueDateButton, descriptionButton, saveTaskButton]

running = True
while running:

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:
                if addTaskButton.rect.collidepoint(event.pos):
                    tab = "addTask"
                    scrollOffset = 0
                    typing = 0
                    resetText()

                elif viewTasksButton.rect.collidepoint(event.pos):
                    tab = "viewTasks"
                    scrollOffset = 0
                    typing = 0
                    resetText()

                elif viewHistoryButton.rect.collidepoint(event.pos):
                    tab = "history"
                    scrollOffset = 0
                    typing = 0
                    resetText()

                elif tab == "addTask":
                    for buttonInd in range(len(addTaskButtons[0:4])):
                        if addTaskButtons[buttonInd].rect.collidepoint(event.pos):
                            typing = buttonInd + 1

                    if priorityButton.rect.collidepoint(event.pos):
                        isPriority = not isPriority

                    elif saveTaskButton.rect.collidepoint(event.pos):
                        saveTask(text)

                elif tab == "viewTasks":
                    for task_id, button in viewTaskButtons.items():
                        rect = button.rect.move(0, -scrollOffset)

                        if rect.collidepoint(event.pos):
                            for task in data:
                                if task["id"] == task_id:
                                    task["completed"] = 1
                                    break

                            with open("tasks.json", "w") as f:
                                json.dump(data, f, indent=4)

                            resetButtons()
                            loadButtons()
                            break

                elif tab == "history":
                    for task_id, button in historyButtons.items():
                        rect = button.rect.move(0, -scrollOffset)

                        if rect.collidepoint(event.pos):
                            for task in data:
                                if task["id"] == task_id:
                                    task["completed"] = 0 if task["completed"] == 1 else 1
                                    break

                            with open("tasks.json", "w") as f:
                                json.dump(data, f, indent=4)

                            resetButtons()
                            loadButtons()
                            break

        if event.type == pygame.KEYDOWN:
            if tab == "addTask":
                keyName = event.unicode

                if typing not in text:
                    if typing != 0:
                        if len(keyName) == 1:
                            text[typing] = keyName
                            addTaskButtons[typing - 1].text = text[typing]
                            addTaskButtons[typing - 1].alpha = 255

                else:
                    if typing != 0:
                        match event.key:
                            case pygame.K_BACKSPACE:
                                text[typing] = text[typing][0:-1]
                            case pygame.K_SPACE:
                                text[typing] += " "
                            case key if len(keyName) != 1:
                                pass
                            case _:
                                if event.unicode.isprintable():
                                    text[typing] += event.unicode

                        if text[typing] != "":
                            addTaskButtons[typing - 1].text = text[typing]
                            addTaskButtons[typing - 1].alpha = 255
                        else:
                            match typing:
                                case 1:
                                    txt = "Name"
                                case 2:
                                    txt = "Category"
                                case 3:
                                    txt = "Due Date (YYYY/MM/DD)"
                                case 4:
                                    txt = "Description"
                                case _:
                                    txt = "Oops... forgot to implement this one!"

                            addTaskButtons[typing - 1].text = txt
                            addTaskButtons[typing - 1].alpha = 128

        if event.type == pygame.MOUSEWHEEL:
            if pygame.Rect(90, 0, 630, 400).collidepoint(pygame.mouse.get_pos()):
                scrollOffset -= event.y * scrollSpeed

    if tab == "viewTasks":
        maxScroll = max(0, len(viewTaskButtons) * 80 - 400)

    elif tab == "history":
        maxScroll = max(0, len(historyButtons) * 80 - 400)

    else:
        maxScroll = 0

    scrollOffset = max(0, min(scrollOffset, maxScroll))

    screen.fill("#171923")
    clock.tick(30)

    for button in switchTabButtons:
        hover(button)

    if tab == "addTask":
        hover(priorityButton)
        for button in addTaskButtons:
            hover(button)

    clip_rect = pygame.Rect(90, 0, 630, 400)
    screen.set_clip(clip_rect)

    if tab == "viewTasks":
        for button in viewTaskButtons.values():
            hover(button, scrollOffset)

    elif tab == "history":
        for button in historyButtons.values():
            hover(button, scrollOffset)

    screen.set_clip(None)
    pygame.display.flip()

pygame.quit()
