#!/usr/bin/python3
"""The menu bar kept the menus of the last program when the next one had none; now it hides them. Argument: the system folder."""
import sys
path = sys.argv[1] + '/usr/share/plasma/plasmoids/org.kde.plasma.appmenu/contents/ui/main.qml'
s = open(path).read()
if 'meridianTasks' not in s:
    for a, b in (('import org.kde.kirigami 2.5 as Kirigami\n', 'import org.kde.kirigami 2.5 as Kirigami\nimport org.kde.taskmanager 0.1 as TaskManager\n'),
                 ('    onViewChanged: {\n', '''    property bool menuFits: true
    TaskManager.TasksModel {
        id: meridianTasks
        groupMode: TaskManager.TasksModel.GroupDisabled
        function look() { root.menuFits = !activeTask.valid || !!data(activeTask, TaskManager.AbstractTasksModel.ApplicationMenuObjectPath); }
        onActiveTaskChanged: look()
        onDataChanged: look()
    }

    onViewChanged: {
'''), ('        id: buttonGrid\n', '        id: buttonGrid\n        opacity: root.menuFits ? 1 : 0\n        enabled: root.menuFits\n')):
        assert s.count(a) == 1, a
        s = s.replace(a, b)
    open(path, 'w').write(s)
