````
Format for parsing

#Inventor V2.0 ascii

#test: %{line|arc|poly|triangle|....}


DrawStyle{ 
    lineWidth %f
} 
Material{
    emissiveColor %f %f %f #RGB   Fråga: Är formatet 0-1, eller heltal eller va?
}
????MarkerSign

#Här börjar en linje
#time
DrawStyle{
    linewidth %f
}
Material{
    emissionColor %f %f %f 
}
Coordinate3{
    point[
        %f %f %f
    ]
}
IndexLineSet{
    coordIndex[
        0
        1
        -1
    ]
}

```

# Import and export reference
https://mevislabdownloads.mevis.de/docs/current/////MeVis/ThirdParty/Documentation/Publish/OpenInventorReference/
