from abc import ABC,abstractmethod
class BaseCheck(ABC):
    check_id:str
    name:str
    description:str
    severity:str
    @abstractmethod
    def execute(self,configuration:dict)->dict:
        pass
