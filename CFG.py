class CFG:

    def __init__(self, nonTerminals: set[str],
                 terminals: set[str],
                 productionRules: set[tuple],
                 startSymbol: str) -> None:

        self.nonTerminals = nonTerminals
        self.terminals = terminals
        self.checkIfProductionRulesProper(productionRules)
        self.productionRules = self.convertProductionRulesToDictionary(productionRules)
        if startSymbol not in nonTerminals:
            raise Exception("Start symbol is not in non terminal set")
        self.startSymbol = startSymbol

    def __str__(self) -> str:

        productionRulesStr = ""

        for nonTerminal in self.productionRules.keys():
            rulesForOneNonTerminal = f"{nonTerminal} ->"
            self.productionRules[nonTerminal].sort()
            for rule in self.productionRules[nonTerminal]:
                if rule == [""]:
                    rule = ["ε"]
                rule = "".join(rule)
                rulesForOneNonTerminal += (" |" if len(rulesForOneNonTerminal) > 5 else "") + f" {rule}"

            if nonTerminal == self.startSymbol:
                productionRulesStr = rulesForOneNonTerminal + "\n" + productionRulesStr
            else:
                productionRulesStr += rulesForOneNonTerminal + "\n"

        return f"""
Non-Terminals: {self.nonTerminals}\n
Terminals: {self.terminals}\n
Production Rules:\n{productionRulesStr}
Start Symbol: \'{self.startSymbol}\'
"""

    def checkIfProductionRulesProper(self, productionRules: set[tuple]):

        usedNonTerminals = set()
        for rule in productionRules:
            if len(rule[0]) != 1:
                raise Exception("Wrong LHS in production rules: Length of LHS must be 1")

            if rule[0] not in self.nonTerminals:
                raise Exception(
                    "Wrong LHS in production rules: There is no \'{}\' in the non terminal set".format(rule[0]))

            for side in rule:
                for symbol in side:
                    if symbol not in self.nonTerminals and symbol not in self.terminals and symbol != " ":
                        raise Exception(
                            """Unknown symbol in production rule: There is no \'{}\'
                            in the non terminal set or terminal set""".format(symbol))
            usedNonTerminals.add(rule[0])

        if len(usedNonTerminals) != len(self.nonTerminals):
            raise Exception("There are one or more unused non-terminal in production rules.")

    def convertProductionRulesToDictionary(self, productionRules: set[tuple]) -> dict:

        productionRulesDict = dict()

        for nonTerminal in self.nonTerminals:
            productionRulesDict[nonTerminal] = []

        for rule in productionRules:
            for i in range(1, len(rule)):
                productionRulesDict[rule[0]].append(rule[i].split(" "))

        return productionRulesDict

    def addRuleToNonTerminal(self, nonTerminal: str, rule: list[str]) -> None:

        if rule not in self.productionRules[nonTerminal]:
            self.productionRules[nonTerminal].append(rule)

    def addNewNonTerminal(self, nonTerminal: str):

        self.nonTerminals.add(nonTerminal)
        self.productionRules[nonTerminal] = []

    def removeRuleOfNonTerminal(self, nonTerminal: str, rule: list[str]):

        self.productionRules[nonTerminal].remove(rule)

        if not self.productionRules[nonTerminal]:
            self.removeNonTerminalFromCFG(nonTerminal)

    def removeNonTerminalFromCFG(self, nonTerminal):

        self.nonTerminals.remove(nonTerminal)
        self.productionRules.pop(nonTerminal)

    def getNonTerminalFromItsRules(self, rules: list[list[str]]) -> str:

        return list(self.productionRules.keys())[list(self.productionRules.values()).index(rules)]


if __name__ == "__main__":
    cfg = CFG({"S", "A"}, {"a", "b"}, {("S", "a S b", ""), ("A", "a b")}, "S")
    print(cfg)
