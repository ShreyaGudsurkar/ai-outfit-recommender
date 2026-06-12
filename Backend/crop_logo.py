from PIL import Image, ImageDraw

def crop_to_circle(input_path, output_path):
    # Open the input image
    img = Image.open(input_path).convert("RGBA")
    
    # Get the bounding box of the non-transparent content to find the actual circle
    # Alternatively, just create a circle mask from the center!
    width, height = img.size
    
    # Create the circular mask
    mask = Image.new('L', (width, height), 0)
    draw = ImageDraw.Draw(mask)
    
    # Draw a white circle filling the square bounds 
    # (assuming the logo is a perfect circle within the square bounds)
    # We might want to crop tightly around the actual circle if it has padding
    bbox = img.getbbox() 
    if bbox:
        # crop to non-transparent first
        img = img.crop(bbox)
        width, height = img.size
        
        # Now apply circle mask to exact bounds
        mask = Image.new('L', (width, height), 0)
        draw = ImageDraw.Draw(mask)
        # create a slight inset to remove strict borders if needed
        inset = 2
        draw.ellipse((inset, inset, width - inset, height - inset), fill=255)
        
        # Apply mask
        img.putalpha(mask)
        img.save(output_path, "PNG")
        print(f"Successfully cropped logo to {width}x{height} circle!")
    else:
        print("Image completely transparent.")

crop_to_circle("../ai-stylist/public/logo.png", "../ai-stylist/public/logo_circle.png")
