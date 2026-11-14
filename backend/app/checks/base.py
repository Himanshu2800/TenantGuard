from abc import ABC,abstractmethod
class BaseCheck(ABC):
    check_id:str
    name:str
    description:str
    severity:str
    platform:str
    def get_platform_configuration(self,configuration:dict)->dict:
        return configuration.get(self.platform,configuration)
    @abstractmethod
    def execute(self,configuration:dict)->list[dict]:
        pass
