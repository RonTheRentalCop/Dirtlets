## Rover Simulation

Goal: I need to be able to accuractly simulate the mapping function of my rovers according to their real world capibilities backed by my real world testing. 

I will go with a 2d map and not a 3d becuase the 3d will take weeks of my time and does not test anything I need. 

My claim focuses more on coordination and faliures, not physics, so a 2d grid should be enough. 

I want to be able to test out the rovers code directly inside this enviornment and be able to transfer it to the rover without change. 

The map will be 2 acers to match the real world size of Douglas Park.

The Rovers will each be an object with a position heading battery level, the sensor will match the Lipdar C1s capibilities with a simulated 12M range for the lidar. This distinction will change how the rover moves and how it will need to navigate the unkown.

The Rover will need to travel at a scaled speed to real life. It also needs to match the batterys capacity and power draw to get accurate lifetimes.

The shared map will be filled with unkowns and as the rovers go it needs to be able to record the obsticals and terrain it traverses on. 

% Coverage of the area = the known cells divided by total reachable cells.

In real life this might mean I need to control the rover to get a full map as a good control and baseline measurement. 

This needs to include frontier finding. Frontiers are knows free cells next to the unkown cells

the rovers need to claim the nearest fronteier so that each rover stays completeting their area without collisions and issues

The Rovers need to assign to not whole unkown areas but sections of the unkown. 

Path Planning: The rovers need to know the location and area of the unkown to reach it and map effectivly. 

Health Score and leadership: 

For IRL
This is not really important unless I have singal issues with the data transfer. If it is an issue I need one communication rover OR I make a fake centeral computing rover by having one rover carry a rasp pi or just follow them with my computer. (For student budgeting reasons this might not happen)

Faliures: Simulate them and or create obsticals in which if they do not avoid they die if they hit the object.

Rovers Die when the battery dies

Rovers will have a faliure rate for baseline testing then I will calculate the faliure rate of the real life rovers and use it as the new realistic calculation for it.

The Big rover I need to compare it to will be just a Bigger Faster Longer sensor range with a larger battery.

This will be modeled via me getting a new list of parts that will match the price of three rovers combined. I will then use estimates to configure this machine. 

Every Peramiter is measured from the real rover or as much as I can get.

I need to run these at least 100 times on randomized maps to ensure a strong sample size.

I can do rover scaling of the amount of them

Ex: 1, 3, 5, 8

The data recorded needs to be

Time to 50% coverage 90% coverage
Final coverage time and success or the amount they got to before faliure 
Overlap

Note on how rovers respond to a co worker going down and how will they finish the job or help the other? Maybe I could add getting stuck.



## Actual Programming Part

numpy matplotlib for grids and the graphs with animations I might need to also use csv. Pygame if I need a better view

Im sure I am missing things but I will find out when I get into the section.


