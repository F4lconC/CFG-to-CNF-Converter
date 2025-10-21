from CFG import CFG


class CFGtoCNFConverter:


    def convert(self, cfg: CFG) -> CFG:

        cfg = self.addNewStartSymbol(cfg)
        cfg = self.eliminateUnitProductions(cfg)
        cfg = self.eliminateEpsilonProduction(cfg)
        cfg = self.eliminateUnitProductions(cfg)
        cfg = self.eliminateNonGenerativeSymbols(cfg)
        cfg = self.eliminateUnreachableSymbols(cfg)
        cfg = self.arrangeRulesOfTerminalsToNonTerminals(cfg)
        cfg = self.breakToTwoNonTerminal(cfg)
        cfg = self.eliminateUnreachableSymbols(cfg)

        return cfg

    def addNewStartSymbol(self, cfg: CFG) -> CFG:
        """
        if the start symbol occurs any rhs create new start symbol
        :param cfg:
        :return:
        """
        startSymbolOccursOnRHS = False
        for rules in cfg.productionRules.values():
            if any(cfg.startSymbol in rule for rule in rules):
                startSymbolOccursOnRHS = True
                break

        if startSymbolOccursOnRHS:
            cfg.addNewNonTerminal("S₀")
            cfg.addRuleToNonTerminal("S₀", [cfg.startSymbol])
            cfg.startSymbol = "S₀"

        return cfg

    def nullable(self, cfg: CFG) -> set[str]:

        nullable = set()

        for nonTerminal, rules in cfg.productionRules.items():
            for rule in rules:
                if rule == [""]:
                    nullable.add(nonTerminal)

        return nullable

    def removeDuplicatesOnRules(self, rules: list[list[str]]):

        newRules = []
        passed = []

        for i in rules:
            if i not in passed:
                newRules.append(i)
                passed.append(i)

        return newRules

    def eliminateEpsilonProduction(self, cfg: CFG) -> CFG:

        nullables = self.nullable(cfg)

        for nullable in nullables:
            for nonTerminal, rules in cfg.productionRules.items():
                for rule in rules:
                    if nullable in rule:
                        indexesOfNullables = [i for i, c in enumerate(rule) if c == nullable]
                        for indexOfNullable in indexesOfNullables:
                            newRule = rule.copy()
                            newRule.pop(indexOfNullable)
                            if not newRule:
                                newRule = [""]
                            cfg.addRuleToNonTerminal(nonTerminal, newRule)
            cfg.productionRules[nullable].remove([""])

        nullables = self.nullable(cfg)
        # if there are still nullable non-terminals other that start symbol
        if not (len(nullables) == 0 or len(nullables) == 1 and list(nullables)[0] == cfg.startSymbol):
            cfg = self.eliminateEpsilonProduction(cfg)

        return cfg

    def getUnitProductions(self, cfg: CFG) -> list[tuple]:

        unitProductions: list[tuple] = []

        for nonTerminal, rules in cfg.productionRules.items():
            for rule in rules:
                if len(rule) == 1 and rule[0] in cfg.nonTerminals:
                    unitProductions.append((nonTerminal, rule))
        return unitProductions

    def eliminateUnitProductions(self, cfg: CFG) -> CFG:

        unitProductions: list[tuple] = self.getUnitProductions(cfg)  # [("S", ["A"]), ("A", ["B"]),....]

        for unitProduction in unitProductions:

            nonTerminal = unitProduction[0]
            unitProductOfNonTerminal = unitProduction[1][0]

            if nonTerminal == unitProductOfNonTerminal:
                cfg.removeRuleOfNonTerminal(nonTerminal, [unitProductOfNonTerminal])
                continue

            cfg.productionRules[nonTerminal] += cfg.productionRules[unitProductOfNonTerminal]
            cfg.productionRules[nonTerminal] = self.removeDuplicatesOnRules(cfg.productionRules[nonTerminal])
            cfg.removeRuleOfNonTerminal(nonTerminal, [unitProductOfNonTerminal])

        unitProductions = self.getUnitProductions(cfg)
        if len(unitProductions) != 0:
            cfg = self.eliminateUnitProductions(cfg)
        return cfg

    def getNonGenerativeSymbols(self, productionRules: dict, nonTerminals: list[str],
                                generativeSymbols: list[str], terminals: list[str], isAnythingChanged: bool) -> list:

        if not isAnythingChanged:
            return [symbol for symbol in nonTerminals if symbol not in generativeSymbols]

        isAnythingChanged = False
        for symbol in nonTerminals:
            if symbol in generativeSymbols:
                continue
            for rule in productionRules[symbol]:
                if all(char in terminals or char in generativeSymbols for char in rule):
                    generativeSymbols.append(symbol)
                    isAnythingChanged = True
                    break

        return self.getNonGenerativeSymbols(productionRules, nonTerminals, generativeSymbols, terminals,
                                            isAnythingChanged)

    def eliminateNonGenerativeSymbols(self, cfg: CFG) -> CFG:

        nonGenerativeSymbols = self.getNonGenerativeSymbols(cfg.productionRules,
                                                            list(cfg.nonTerminals),
                                                            [cfg.startSymbol],
                                                            list(cfg.terminals),
                                                            True)
        # to delete all rules has occurrences of non-generative non-terminals
        for nonTerminal, rules in cfg.productionRules.items():
            for rule in rules:
                if any(char in rule for char in nonGenerativeSymbols):
                    cfg.removeRuleOfNonTerminal(nonTerminal, rule)

        for nonGenerativeSymbol in nonGenerativeSymbols:
            cfg.removeNonTerminalFromCFG(nonGenerativeSymbol)

        return cfg

    def unreachable(self, productionRules: dict, nonTerminals: list[str], reachableSymbols: list[str],
                    visited: list[str],
                    isAnythingChanged: bool) -> list[str]:

        if not isAnythingChanged:
            return [symbol for symbol in nonTerminals if symbol not in reachableSymbols]

        isAnythingChanged = False
        for reachableSymbol in reachableSymbols:
            if reachableSymbol in visited:
                continue

            for rule in productionRules[reachableSymbol]:
                for symbol in rule:
                    if symbol in nonTerminals and symbol not in visited and symbol not in reachableSymbols:
                        reachableSymbols.append(symbol)
                        isAnythingChanged = True

            visited.append(reachableSymbol)

        return self.unreachable(productionRules, nonTerminals, reachableSymbols, visited, isAnythingChanged)

    def eliminateUnreachableSymbols(self, cfg: CFG):

        unreachableSymbols = self.unreachable(cfg.productionRules, list(cfg.nonTerminals), [cfg.startSymbol],
                                              [], True)

        for unreachableSymbol in unreachableSymbols:
            cfg.removeNonTerminalFromCFG(unreachableSymbol)

        return cfg

    def arrangeRulesOfTerminalsToNonTerminals(self, cfg: CFG):

        subscripts = ["₀", "₁", "₂", "₃", "₄", "₅", "₆", "₇", "₈", "₉"]

        counterOfCreatedNewNonTerminal = 0
        for terminal in cfg.terminals:
            newNonTerminal = "X" + "".join([subscripts[int(digit)] for digit in str(counterOfCreatedNewNonTerminal)])
            cfg.addNewNonTerminal(newNonTerminal)
            cfg.addRuleToNonTerminal(newNonTerminal, [terminal])
            counterOfCreatedNewNonTerminal += 1

        for nonTerminal in cfg.productionRules.keys():
            rules = [rule for rule in cfg.productionRules[nonTerminal]
                     if len(rule) > 1 and any(terminal in rule for terminal in cfg.terminals)]

            # convert rule to string to use replace func
            for rule in rules:
                ruleWithOnlyNonTerminals = " ".join(rule)
                for terminal in cfg.terminals:
                    ruleWithOnlyNonTerminals = (ruleWithOnlyNonTerminals.
                                                replace(terminal, cfg.getNonTerminalFromItsRules([[terminal]])))

                cfg.addRuleToNonTerminal(nonTerminal, ruleWithOnlyNonTerminals.split(" "))
                cfg.removeRuleOfNonTerminal(nonTerminal, rule)

        return cfg

    def breakToTwoNonTerminal(self, cfg: CFG) -> CFG:

        subscripts = ["₀", "₁", "₂", "₃", "₄", "₅", "₆", "₇", "₈", "₉"]

        counterForNewNonTerminals = 0
        keys = list(cfg.productionRules.keys())
        for nonTerminal in keys:
            for rule in cfg.productionRules[nonTerminal]:
                if len(rule) > 2:
                    index = 1
                    while index < len(rule) - 1:

                        newNonTerminalRule = rule[index:]
                        nameOfNonTerminal = ""
                        try:
                            nameOfNonTerminal += cfg.getNonTerminalFromItsRules([newNonTerminalRule])
                        except ValueError:
                            nameOfNonTerminal += "Y" + "".join(
                                [subscripts[int(digit)] for digit in str(counterForNewNonTerminals)])
                            counterForNewNonTerminals += 1

                            cfg.addNewNonTerminal(nameOfNonTerminal)
                            cfg.addRuleToNonTerminal(nameOfNonTerminal, newNonTerminalRule)

                        ruleWithTwoNonTerminal = [rule[index - 1], nameOfNonTerminal]
                        cfg.addRuleToNonTerminal(nonTerminal, ruleWithTwoNonTerminal)
                        index += 1
                    cfg.removeRuleOfNonTerminal(nonTerminal, rule)
        return cfg


#if __name__ == "__main__":
#    converter = CFGtoCNFConverter()

#    cfg1 = CFG({"S", "A", "B"}, {"a", "b"}, {("S", "B", "a A", "a", "S"), ("A", "a B B", ""), ("B", "A a", "b")}, "S")
#    cfg2 = CFG({"S", "A", "B"}, {"a", "b"}, {("S", "A S B"), ("A", "a A S", "a", ""), ("B", "S b S", "A", "b b")}, "S")
#    cfg3 = CFG({"S", "A", "B"}, {"a", "b"}, {("S", "A A A", "B"), ("A", "a A", "B"), ("B", "")}, "S")
#    cfg4 = CFG({"S", "A", "B", "C"}, {"a", "b"}, {("S", "A B S", "B b"), ("A", "a A", ""), ("B", "b", ""), ("C", "a b")}, "S")
#    cfg5 = CFG({"S", "A", "B", "C"}, {"a", "b"}, {("S", "A B S", "B b"), ("A", "a A B", "C", ""), ("B", "b", "A"), ("C", "a b")}, "S")

#    print(converter.convert(cfg1))
#    print("-----------------------------------------------------------------")
#    print(converter.convert(cfg2))
#    print("-----------------------------------------------------------------")
#    print(converter.convert(cfg3))
#    print("-----------------------------------------------------------------")
#    print(converter.convert(cfg4))
#    print("-----------------------------------------------------------------")
#    print(converter.convert(cfg5))


