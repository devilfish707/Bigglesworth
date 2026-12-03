# *-* encoding: utf-8 *-*

from Qt import QtCore

#from bigglesworth.version import __version__

LogInfo, LogDebug, LogWarning, LogCritical, LogFatal = list(range(5))

#library roles
UidRole = QtCore.Qt.UserRole + 1
DataRole = UidRole + 1
CatRole = DataRole + 1
LocationRole = CatRole + 1
TagsRole = LocationRole + 1
TagColorRole = TagsRole + 1
HoverRole = QtCore.Qt.UserRole + 64

#library model data
UidColumn, LocationColumn, NameColumn, CatColumn, TagsColumn, FactoryColumn = list(range(6))
headerLabels = {
    NameColumn: 'Name', 
    CatColumn: 'Category', 
    TagsColumn: 'Tags'
    }

#tag roles
nameRole = QtCore.Qt.UserRole + 1
backgroundRole = nameRole + 1
foregroundRole = backgroundRole + 1

#blofeld constants
INIT = 0xf0
END = 0xf7
BROADCAST = 0x7f
CHK = 0x7f
IDW = 0x3e
IDE = 0x13
SNDR = 0
SNDD = 0x10
SNDP = 0x20
MULR = 1
MULD = 0x11
GLBR = 0x4
GLBD = 0x14
WTBD = 0x12


factoryPresets = ['blofeld_fact_200801', 'blofeld_fact_200802', 'blofeld_fact_201200']
#factoryPresetsPaths = ['presets/{}.mid'.format(f) for f in factoryPresets]
factoryPresetsNames = ['Waldorf Factory Jan.2008', 'Waldorf Factory Feb.2008', 'Waldorf Factory 2012']
#factoryPresetsNamesDict = {f:n for f, n in zip(factoryPresets, factoryPresetsNames)}
factoryPresetsNamesDict = dict(list(zip(factoryPresets, factoryPresetsNames)))
#    'blofeld_fact_200801': 'Waldorf Factory Jan.2008', 
#    'blofeld_fact_200802': 'Waldorf Factory Feb.2008', 
#    'blofeld_fact_201200': 'Waldorf Factory 2012', 
#    }

ord2chr = {
    0: ' ', 
    1: ' ', 
    2: ' ', 
    3: ' ', 
    4: ' ', 
    5: ' ', 
    6: ' ', 
    7: ' ', 
    8: ' ', 
    9: ' ', 
    10: ' ', 
    11: ' ', 
    12: ' ', 
    13: ' ', 
    14: ' ', 
    15: ' ', 
    16: ' ', 
    17: ' ', 
    18: ' ', 
    19: ' ', 
    20: ' ', 
    21: ' ', 
    22: ' ', 
    23: ' ', 
    24: ' ', 
    25: ' ', 
    26: ' ', 
    27: ' ', 
    28: ' ', 
    29: ' ', 
    30: ' ', 
    31: ' ', 
    32: ' ', 
    33: '!', 
    34: '"', 
    35: '#', 
    36: '$', 
    37: '%', 
    38: '&', 
    39: "'", 
    40: '(', 
    41: ')', 
    42: '*', 
    43: '+', 
    44: ',', 
    45: '-', 
    46: '.', 
    47: '/', 
    48: '0', 
    49: '1', 
    50: '2', 
    51: '3', 
    52: '4', 
    53: '5', 
    54: '6', 
    55: '7', 
    56: '8', 
    57: '9', 
    58: ':', 
    59: ';', 
    60: '<', 
    61: '=', 
    62: '>', 
    63: '?', 
    64: '@', 
    65: 'A', 
    66: 'B', 
    67: 'C', 
    68: 'D', 
    69: 'E', 
    70: 'F', 
    71: 'G', 
    72: 'H', 
    73: 'I', 
    74: 'J', 
    75: 'K', 
    76: 'L', 
    77: 'M', 
    78: 'N', 
    79: 'O', 
    80: 'P', 
    81: 'Q', 
    82: 'R', 
    83: 'S', 
    84: 'T', 
    85: 'U', 
    86: 'V', 
    87: 'W', 
    88: 'X', 
    89: 'Y', 
    90: 'Z', 
    91: '[', 
    92: '\\', 
    93: ']', 
    94: '^', 
    95: '_', 
    96: '`', 
    97: 'a', 
    98: 'b', 
    99: 'c', 
    100: 'd', 
    101: 'e', 
    102: 'f', 
    103: 'g', 
    104: 'h', 
    105: 'i', 
    106: 'j', 
    107: 'k', 
    108: 'l', 
    109: 'm', 
    110: 'n', 
    111: 'o', 
    112: 'p', 
    113: 'q', 
    114: 'r', 
    115: 's', 
    116: 't', 
    117: 'u', 
    118: 'v', 
    119: 'w', 
    120: 'x', 
    121: 'y', 
    122: 'z', 
    123: '{', 
    124: '|', 
    125: '}', 
    126: '~', 
    127: '°', 
    }

chr2ord = {
    ' ': 32,
    '!': 33,
    '"': 34,
    '#': 35,
    '$': 36,
    '%': 37,
    '&': 38,
    "'": 39,
    '(': 40,
    ')': 41,
    '*': 42,
    '+': 43,
    ',': 44,
    '-': 45,
    '.': 46,
    '/': 47,
    '0': 48,
    '1': 49,
    '2': 50,
    '3': 51,
    '4': 52,
    '5': 53,
    '6': 54,
    '7': 55,
    '8': 56,
    '9': 57,
    ':': 58,
    ';': 59,
    '<': 60,
    '=': 61,
    '>': 62,
    '?': 63,
    '@': 64,
    'A': 65,
    'B': 66,
    'C': 67,
    'D': 68,
    'E': 69,
    'F': 70,
    'G': 71,
    'H': 72,
    'I': 73,
    'J': 74,
    'K': 75,
    'L': 76,
    'M': 77,
    'N': 78,
    'O': 79,
    'P': 80,
    'Q': 81,
    'R': 82,
    'S': 83,
    'T': 84,
    'U': 85,
    'V': 86,
    'W': 87,
    'X': 88,
    'Y': 89,
    'Z': 90,
    '[': 91,
    '\\': 92,
    ']': 93,
    '^': 94,
    '_': 95,
    '`': 96,
    'a': 97,
    'b': 98,
    'c': 99,
    'd': 100,
    'e': 101,
    'f': 102,
    'g': 103,
    'h': 104,
    'i': 105,
    'j': 106,
    'k': 107,
    'l': 108,
    'm': 109,
    'n': 110,
    'o': 111,
    'p': 112,
    'q': 113,
    'r': 114,
    's': 115,
    't': 116,
    'u': 117,
    'v': 118,
    'w': 119,
    'x': 120,
    'y': 121,
    'z': 122,
    '{': 123,
    '|': 124,
    '}': 125,
    '~': 126,
    '°': 127, 
    }


class MouseActions(object):
    def __init__(self, *actionData):
        self.actions = list(range(len(actionData)))
        self.actionInfo = []
        for actionId, (attr, iconName, label, toolTip) in enumerate(actionData):
            setattr(self, attr, actionId)
            self.actionInfo.append((iconName, label, toolTip))

DoubleClickActions = MouseActions(
    ('Edit', 'dial', 'Edit', 'Open sound in Editor'), 
    ('Dump', 'dump', 'Dump', 'Dump to Sound Edit Buffer'), 
    ('Rename', 'document-edit', 'Rename', 'Rename sounds'), 
)


SingleClickActions = MouseActions(
        ('Select', 'select', 'Sel.', 'Select sounds'), 
        ('ProgChange', 'dump', 'Prog', 'Send bank/program'), 
)

class TemplateClass(object):
    def __init__(self, fullName, dbName, params, groupDelta=None):
        self.fullName = fullName
        self.dbName = dbName
        self.params = params
        self.groupDelta = groupDelta
        self.single = True if groupDelta is not None else False

SingleOsc = TemplateClass('Oscillator', 'singleOsc', list(range(1, 17)), 16)
GroupOsc = TemplateClass('Oscillators', 'osc', list(range(1, 52)))
SingleFilter = TemplateClass('Filter', 'singleFilter', list(range(77, 96)), 20)
GroupFilter = TemplateClass('Filters', 'filters', list(range(77, 118)))
SingleEffect = TemplateClass('Effect', 'singleEffect', list(range(128, 144)), 16)
GroupEffect = TemplateClass('Effects', 'effects', list(range(128, 160)))
SingleLFO = TemplateClass('LFO', 'singleLfo', list(range(160, 171)), 12)
GroupLFO = TemplateClass('LFOs', 'lfo', list(range(160, 195)))
SingleEnvelope = TemplateClass('Envelope', 'singleEnv', list(range(196, 206)), 12)
GroupEnvelope = TemplateClass('Envelopes', 'env', list(range(196, 242)))
Arpeggiator = TemplateClass('Arpeggiator', 'arpeggiator', list(range(311, 359)))

templates = (
    (SingleOsc, GroupOsc), 
    (SingleFilter, GroupFilter), 
    (SingleEffect, GroupEffect), 
    (SingleLFO, GroupLFO), 
    (SingleEnvelope, GroupEnvelope), 
    (Arpeggiator, None), 
    )

templateGroupDict = {
    'osc1Frame': (GroupOsc, SingleOsc, 0), 
    'osc2Frame': (GroupOsc, SingleOsc, 1), 
    'osc3Frame': (GroupOsc, SingleOsc, 2), 
    'lfo1Frame': (GroupLFO, SingleLFO, 0), 
    'lfo2Frame': (GroupLFO, SingleLFO, 1), 
    'lfo3Frame': (GroupLFO, SingleLFO, 2), 
    'filtersFrame': (GroupFilter, None, None), 
    'filter1Frame': (GroupFilter, SingleFilter, 0), 
    'filter2Frame': (GroupFilter, SingleFilter, 1), 
    'efx1Frame': (GroupEffect, SingleEffect, 0), 
    'efx2Frame': (GroupEffect, SingleEffect, 1),
    'arpeggiatorFrame': (Arpeggiator, None, None), 
    'filterEnvelopeFrame': (GroupEnvelope, SingleEnvelope, 0), 
    'amplifierEnvelopeFrame': (GroupEnvelope, SingleEnvelope, 1), 
    'envelope3Frame': (GroupEnvelope, SingleEnvelope, 2), 
    'envelope4Frame': (GroupEnvelope, SingleEnvelope, 3), 
    }
