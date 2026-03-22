import rev
import commands2
from constants import DriveConstants

class Shooter(commands2.Subsystem):
    def __init__(self):
        super().__init__()
        self.setName("Shooter")

        self.Shoot1 = rev.SparkMax(
            DriveConstants.Shoot1, rev.SparkLowLevel.MotorType.kBrushless
        )
        self.Shoot2 = rev.SparkMax(
            DriveConstants.Shoot2, rev.SparkLowLevel.MotorType.kBrushless
        )
    def startShoot(self,speed):
        self.Shoot1.set(speed)
        self.Shoot2.set(speed)
    def stopShoot(self):
        self.Shoot1.set(0)
        self.Shoot2.set(0)